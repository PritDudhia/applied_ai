"""
🚀 DUAL MODEL Weather Forecasting for Canada
XGBoost + Random Forest Ensemble for Better Accuracy
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_auc_score, average_precision_score
import joblib
import requests
from datetime import datetime, timedelta
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

class NASAPowerData:
    """NASA POWER data fetcher for Canadian locations"""
    
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
    PARAMETERS = [
        'PRECTOTCORR',  # Precipitation
        'T2M',          # Temperature
        'RH2M',         # Humidity
        'WS10M',        # Wind Speed
        'PS',           # Pressure
    ]
    
    @classmethod
    def fetch_training_data(cls, latitude, longitude, years=4):
        """Fetch historical data for Canadian locations"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365 * years)
        
        params = {
            'parameters': ','.join(cls.PARAMETERS),
            'community': 'ag',
            'longitude': longitude,
            'latitude': latitude,
            'start': start_date.strftime('%Y%m%d'),
            'end': end_date.strftime('%Y%m%d'),
            'format': 'JSON'
        }
        
        try:
            print(f"📡 Fetching data for ({latitude}, {longitude})...")
            response = requests.get(cls.BASE_URL, params=params, timeout=45)
            response.raise_for_status()
            
            data = response.json()
            parameter_data = data['properties']['parameter']
            
            dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            records = []
            
            for date in dates:
                record = {'date': datetime.strptime(date, '%Y%m%d')}
                for param in cls.PARAMETERS:
                    value = parameter_data[param].get(date, np.nan)
                    if value == -999 or value is None:
                        value = np.nan
                    record[param] = value
                records.append(record)
            
            df = pd.DataFrame(records)
            
            column_mapping = {
                'PRECTOTCORR': 'rainfall',
                'T2M': 'temperature',
                'RH2M': 'humidity',
                'WS10M': 'wind_speed',
                'PS': 'pressure',
            }
            
            df = df.rename(columns=column_mapping)
            print(f"✅ Data fetched: {len(df)} records")
            return df
            
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None

def create_canadian_weather_labels(df):
    """Create weather event labels for Canadian precipitation patterns"""
    df = df.copy()
    
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    
    # Canadian seasons
    df['season'] = df['month'].apply(lambda x: 
        1 if 3 <= x <= 5 else  # Spring
        2 if 6 <= x <= 8 else  # Summer
        3 if 9 <= x <= 11 else  # Fall
        4  # Winter
    )
    
    # Significant precipitation event (>5mm daily)
    df['significant_precip'] = 0
    
    precip_conditions = (
        (df['rainfall'] > 5.0) &
        (df['humidity'] > 60) &
        (df['temperature'] > 0)  # Above freezing
    )
    
    df.loc[precip_conditions, 'significant_precip'] = 1
    
    # Focus on growing season (April-October)
    train_mask = (df['month'] >= 4) & (df['month'] <= 10)
    df = df[train_mask].copy()
    
    print(f"🎯 Significant precipitation days: {df['significant_precip'].sum()} out of {len(df)}")
    
    return df

def engineer_canadian_features(df):
    """Create features specific to Canadian weather patterns"""
    df = df.copy()
    
    # Basic temporal features
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    df['week_of_year'] = df['date'].dt.isocalendar().week
    
    # Growing season progress
    df['days_since_april1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-04-01')).dt.days
    df['growing_season_progress'] = df['days_since_april1'].clip(lower=0, upper=213) / 213
    
    # Rolling statistics (multiple windows)
    windows = [3, 7, 14, 30]
    for window in windows:
        df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
        df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
        df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
        df[f'rainfall_std{window}'] = df['rainfall'].rolling(window, min_periods=1).std().fillna(0)
    
    # Lag features
    lags = [1, 2, 3, 7, 14]
    for lag in lags:
        df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
        df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
        df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
        df[f'pressure_lag{lag}'] = df['pressure'].shift(lag)
    
    # Change features
    df['temperature_change'] = df['temperature'].diff()
    df['pressure_change'] = df['pressure'].diff()
    df['humidity_change'] = df['humidity'].diff()
    df['rainfall_change'] = df['rainfall'].diff()
    
    # Rate of change
    df['temperature_change_rate'] = df['temperature'].diff() / df['temperature'].shift(1).replace(0, 1)
    df['pressure_change_rate'] = df['pressure'].diff() / df['pressure'].shift(1).replace(0, 1)
    
    # Canadian seasonal markers
    df['is_spring'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
    df['is_summer'] = ((df['month'] >= 6) & (df['month'] <= 8)).astype(int)
    df['is_fall'] = ((df['month'] >= 9) & (df['month'] <= 11)).astype(int)
    df['is_winter'] = ((df['month'] == 12) | (df['month'] <= 2)).astype(int)
    
    # Weather interactions
    df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
    df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    df['temp_pressure_interaction'] = df['temperature'] * df['pressure'] / 1000
    
    # Cumulative rainfall
    df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
    df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    df['rainfall_intensity'] = df['rainfall'] / (df['rainfall_ma7'] + 0.1)
    
    # Growing degree days (base 5°C for Canadian crops)
    df['gdd'] = df['temperature'].apply(lambda x: max(0, x - 5))
    df['gdd_cumulative_30d'] = df['gdd'].rolling(30, min_periods=1).sum()
    
    # Frost risk
    df['frost_risk'] = (df['temperature'] < 3).astype(int)
    df['frost_days_7d'] = df['frost_risk'].rolling(7, min_periods=1).sum()
    
    # Fill NaN values
    df = df.fillna(method='ffill').fillna(method='bfill').fillna(0)
    df = df.replace([np.inf, -np.inf], 0)
    
    print(f"🔧 Engineered {len(df.columns)} features")
    return df

def train_xgboost_model(X_train, y_train, X_test, y_test, location_name):
    """Train XGBoost model"""
    print(f"🚀 Training XGBoost for {location_name}...")
    
    params = {
        'max_depth': 8,
        'learning_rate': 0.1,
        'n_estimators': 200,
        'objective': 'binary:logistic',
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'random_state': 42,
        'n_jobs': -1,
        'eval_metric': 'logloss'
    }
    
    model = xgb.XGBClassifier(**params)
    model.fit(X_train, y_train, verbose=False)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"✅ XGBoost Accuracy: {accuracy:.3f}")
    
    return model, accuracy

def train_randomforest_model(X_train, y_train, X_test, y_test, location_name):
    """Train Random Forest model"""
    print(f"🌳 Training Random Forest for {location_name}...")
    
    params = {
        'n_estimators': 200,
        'max_depth': 15,
        'min_samples_split': 5,
        'min_samples_leaf': 2,
        'max_features': 'sqrt',
        'random_state': 42,
        'n_jobs': -1
    }
    
    model = RandomForestClassifier(**params)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"✅ Random Forest Accuracy: {accuracy:.3f}")
    
    return model, accuracy

def train_dual_models_for_location(lat, lon, location_name):
    """Train both XGBoost and Random Forest models"""
    print(f"\n🎯 TRAINING DUAL MODELS: {location_name} ({lat}, {lon})")
    print("="*60)
    
    # Fetch data
    df = NASAPowerData.fetch_training_data(lat, lon, years=4)
    if df is None or len(df) < 100:
        print(f"❌ Insufficient data for {location_name}")
        return None
    
    # Create labels and features
    df = create_canadian_weather_labels(df)
    df = engineer_canadian_features(df)

    # IMPORTANT: predict next-day significant precipitation to avoid leakage
    df['target'] = df['significant_precip'].shift(-1)
    df = df.dropna(subset=['target']).copy()
    df['target'] = df['target'].astype(int)
    
    if len(df) < 50:
        print(f"❌ Not enough data after processing for {location_name}")
        return None
    
    # Select features
    exclude_cols = ['date', 'significant_precip', 'target']
    feature_columns = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_columns]
    y = df['target']
    
    # Provide a time-series cross-validation to estimate generalization
    tscv = TimeSeriesSplit(n_splits=5)
    xgb_cv_scores = []
    rf_cv_scores = []
    xgb_cv_pr = []
    rf_cv_pr = []
    # Use a lightweight CV loop to compute ROC AUC and PR-AUC
    for train_idx, test_idx in tscv.split(X):
        X_tr, X_val = X.iloc[train_idx], X.iloc[test_idx]
        y_tr, y_val = y.iloc[train_idx], y.iloc[test_idx]

        # Train XGBoost on fold
        try:
            xgb_fold = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=100)
            xgb_fold.fit(X_tr, y_tr)
            xgb_probs = xgb_fold.predict_proba(X_val)[:, 1]
            if len(set(y_val)) > 1:
                xgb_cv_scores.append(roc_auc_score(y_val, xgb_probs))
                xgb_cv_pr.append(average_precision_score(y_val, xgb_probs))
        except Exception:
            pass

        # Train RF on fold
        try:
            rf_fold = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            rf_fold.fit(X_tr, y_tr)
            rf_probs = rf_fold.predict_proba(X_val)[:, 1]
            if len(set(y_val)) > 1:
                rf_cv_scores.append(roc_auc_score(y_val, rf_probs))
                rf_cv_pr.append(average_precision_score(y_val, rf_probs))
        except Exception:
            pass

    def mean_or_none(lst):
        return float(np.mean(lst)) if lst else None

    print(f"🔁 TimeSeries CV - XGBoost ROC AUC: {mean_or_none(xgb_cv_scores)} | PR-AUC: {mean_or_none(xgb_cv_pr)}")
    print(f"🔁 TimeSeries CV - RF ROC AUC: {mean_or_none(rf_cv_scores)} | PR-AUC: {mean_or_none(rf_cv_pr)}")

    # Split data (80/20 contiguous holdout)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    if len(X_train) == 0 or len(X_test) == 0:
        print(f"❌ Not enough data for train/test split in {location_name}")
        return None
    
    # Train both models
    xgb_model, xgb_accuracy = train_xgboost_model(X_train, y_train, X_test, y_test, location_name)
    rf_model, rf_accuracy = train_randomforest_model(X_train, y_train, X_test, y_test, location_name)
    
    # Ensemble predictions
    xgb_pred_proba = xgb_model.predict_proba(X_test)[:, 1]
    rf_pred_proba = rf_model.predict_proba(X_test)[:, 1]
    ensemble_pred_proba = (xgb_pred_proba + rf_pred_proba) / 2
    ensemble_pred = (ensemble_pred_proba >= 0.5).astype(int)
    ensemble_accuracy = accuracy_score(y_test, ensemble_pred)
    
    print(f"\n🎭 ENSEMBLE Accuracy: {ensemble_accuracy:.3f}")
    print("\n📊 Classification Report (Ensemble):")
    print(classification_report(y_test, ensemble_pred, zero_division=0))
    
    # Package models
    model_data = {
        'xgboost_model': xgb_model,
        'randomforest_model': rf_model,
        'feature_names': feature_columns,
        'location': location_name,
        'coordinates': (lat, lon),
        'xgb_accuracy': xgb_accuracy,
        'rf_accuracy': rf_accuracy,
        'ensemble_accuracy': ensemble_accuracy,
        'training_date': datetime.now(),
        'data_points': len(df)
    }
    
    return model_data

def main():
    """Main training execution for Canadian locations"""
    print("🍁 CANADIAN WEATHER FORECASTING - DUAL MODEL TRAINING")
    print("📍 XGBoost + Random Forest Ensemble")
    print("="*60)
    
    # Major Canadian agricultural regions
    locations = [
        ('Toronto-ON', 43.65, -79.38),
        ('Montreal-QC', 45.50, -73.57),
        ('Vancouver-BC', 49.28, -123.12),
        ('Calgary-AB', 51.05, -114.07),
        ('Winnipeg-MB', 49.90, -97.14),
        ('Saskatoon-SK', 52.13, -106.67),
        ('Regina-SK', 50.45, -104.62),
        ('Edmonton-AB', 53.55, -113.47),
    ]
    
    trained_models = {}
    
    for location_name, lat, lon in locations:
        model_data = train_dual_models_for_location(lat, lon, location_name)
        if model_data:
            trained_models[location_name] = model_data
    
    # Save the best ensemble model
    if trained_models:
        best_location = max(trained_models.keys(), 
                           key=lambda x: trained_models[x]['ensemble_accuracy'])
        best_model = trained_models[best_location]
        
        # Save both models with Canada-specific filenames (app prefers these)
        joblib.dump(best_model['xgboost_model'], 'models/canada_rain_model_xgboost.pkl')
        joblib.dump(best_model['randomforest_model'], 'models/canada_rain_model_randomforest.pkl')
        joblib.dump(best_model['feature_names'], 'models/canada_feature_names_xgboost.pkl')

        # Save ensemble metadata (Canada)
        ensemble_metadata = {
            'location': best_model['location'],
            'coordinates': best_model['coordinates'],
            'xgb_accuracy': best_model['xgb_accuracy'],
            'rf_accuracy': best_model['rf_accuracy'],
            'ensemble_accuracy': best_model['ensemble_accuracy'],
            'training_date': best_model['training_date'],
            'feature_names': best_model['feature_names']
        }
        joblib.dump(ensemble_metadata, 'models/canada_ensemble_metadata.pkl')

        print(f"\n{'='*60}")
        print(f"🎉 TRAINING COMPLETED! (Canada models)")
        print(f"🏆 Best Location: {best_location}")
        print(f"📈 XGBoost Accuracy: {best_model['xgb_accuracy']:.3f}")
        print(f"📈 Random Forest Accuracy: {best_model['rf_accuracy']:.3f}")
        print(f"🎭 Ensemble Accuracy: {best_model['ensemble_accuracy']:.3f}")
        print(f"💾 Models saved:")
        print(f"   - canada_rain_model_xgboost.pkl")
        print(f"   - canada_rain_model_randomforest.pkl")
        print(f"   - canada_ensemble_metadata.pkl")
        print(f"{'='*60}")
        
    else:
        print("❌ No models were trained successfully")

if __name__ == "__main__":
    import os
    os.makedirs('models', exist_ok=True)
    main()