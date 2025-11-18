"""
🚀 OPTIMIZED Monsoon Forecasting for India
XGBoost model trained on Indian monsoon patterns
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import requests
from datetime import datetime, timedelta
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

class NASAPowerData:
    """NASA POWER data fetcher for Indian locations"""
    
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
        """Fetch historical data for Indian locations"""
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
            
            # Convert to DataFrame
            dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            records = []
            
            for date in dates:
                record = {'date': datetime.strptime(date, '%Y%m%d')}
                for param in cls.PARAMETERS:
                    value = parameter_data[param].get(date, np.nan)
                    # Handle missing values
                    if value == -999 or value is None:
                        value = np.nan
                    record[param] = value
                records.append(record)
            
            df = pd.DataFrame(records)
            
            # Rename columns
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

def create_indian_monsoon_labels(df):
    """Create monsoon labels based on Indian monsoon patterns"""
    df = df.copy()
    
    # Temporal features
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    
    # Indian monsoon season: June to September
    df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
    
    # Monsoon onset: significant rain in monsoon season with specific conditions
    df['monsoon_onset'] = 0
    
    # Indian monsoon criteria
    monsoon_conditions = (
        (df['is_monsoon_season'] == 1) & 
        (df['rainfall'] > 2.5) &  # Significant rainfall
        (df['humidity'] > 70) &   # High humidity
        (df['wind_speed'] > 3)    # Monsoon winds
    )
    
    df.loc[monsoon_conditions, 'monsoon_onset'] = 1
    
    # Focus on transition months (April-July) for training
    train_mask = (df['month'] >= 4) & (df['month'] <= 7)
    df = df[train_mask].copy()
    
    print(f"🎯 Monsoon days identified: {df['monsoon_onset'].sum()} out of {len(df)}")
    
    return df

def engineer_indian_features(df):
    """Create features specific to Indian monsoon patterns"""
    df = df.copy()
    
    # 1. Basic temporal features
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
    # 2. Indian monsoon progression features
    df['days_since_june1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-06-01')).dt.days
    df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122  # June to Sep
    
    # 3. Rolling statistics for Indian monsoon patterns
    windows = [3, 7, 14]
    for window in windows:
        df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
        df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
        df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
    
    # 4. Lag features
    lags = [1, 2, 3, 7]
    for lag in lags:
        df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
        df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
        df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
    
    # 5. Change features
    df['temperature_change'] = df['temperature'].diff()
    df['pressure_change'] = df['pressure'].diff()
    df['humidity_change'] = df['humidity'].diff()
    
    # 6. Indian seasonal markers
    df['is_pre_monsoon'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
    df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
    df['is_post_monsoon'] = ((df['month'] >= 10) & (df['month'] <= 12)).astype(int)
    
    # 7. Weather interactions
    df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
    df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    
    # 8. Cumulative rainfall
    df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
    df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    
    # Fill NaN values
    df = df.fillna(method='ffill').fillna(method='bfill').fillna(0)
    df = df.replace([np.inf, -np.inf], 0)
    
    print(f"🔧 Engineered {len(df.columns)} features")
    return df

def train_xgboost_model(X_train, y_train, X_test, y_test, location_name):
    """Train optimized XGBoost model"""
    print(f"🚀 Training XGBoost for {location_name}...")
    
    # Optimized parameters for Indian monsoon
    params = {
        'max_depth': 8,
        'learning_rate': 0.1,
        'n_estimators': 200,
        'objective': 'binary:logistic',
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'random_state': 42,
        'n_jobs': -1,
    }
    
    model = xgb.XGBClassifier(**params)
    model.fit(X_train, y_train, verbose=False)
    
    # Predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Evaluation
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"✅ {location_name} - Accuracy: {accuracy:.3f}")
    print(classification_report(y_test, y_pred))
    
    return model, accuracy

def train_model_for_location(lat, lon, location_name):
    """Complete training pipeline"""
    print(f"\n🎯 TRAINING: {location_name} ({lat}, {lon})")
    
    # Fetch data
    df = NASAPowerData.fetch_training_data(lat, lon, years=4)
    if df is None or len(df) < 100:
        print(f"❌ Insufficient data for {location_name}")
        return None
    
    # Create labels and features
    df = create_indian_monsoon_labels(df)
    df = engineer_indian_features(df)
    
    if len(df) < 50:
        print(f"❌ Not enough data after processing for {location_name}")
        return None
    
    # Select features
    exclude_cols = ['date', 'monsoon_onset']
    feature_columns = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_columns]
    y = df['monsoon_onset']
    
    # Split data
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    if len(X_train) == 0 or len(X_test) == 0:
        print(f"❌ Not enough data for train/test split in {location_name}")
        return None
    
    # Train model
    model, accuracy = train_xgboost_model(X_train, y_train, X_test, y_test, location_name)
    
    # Prepare model package
    model_data = {
        'model': model,
        'feature_names': feature_columns,
        'location': location_name,
        'coordinates': (lat, lon),
        'accuracy': accuracy,
        'training_date': datetime.now(),
        'data_points': len(df)
    }
    
    return model_data

def main():
    """Main training execution for Indian locations"""
    print("🚀 INDIAN MONSOON FORECASTING MODEL TRAINING")
    print("📍 Focusing on Indian Agricultural Regions")
    print("="*60)
    
    # Major Indian agricultural locations
    locations = [
        ('Kerala', 10.8505, 76.2711),
        ('Karnataka', 12.9716, 77.5946),
        ('Maharashtra', 18.5204, 73.8567),
        ('Tamil Nadu', 13.0827, 80.2707),
        ('Punjab', 31.1471, 75.3412),
        ('West Bengal', 22.5726, 88.3639),
        ('Uttar Pradesh', 26.8467, 80.9462),
        ('Gujarat', 22.2587, 71.1924),
    ]
    
    trained_models = {}
    
    for location_name, lat, lon in locations:
        model_data = train_model_for_location(lat, lon, location_name)
        if model_data:
            trained_models[location_name] = model_data
    
    # Save the best model
    if trained_models:
        best_location = max(trained_models.keys(), 
                           key=lambda x: trained_models[x]['accuracy'])
        best_model = trained_models[best_location]
        
        # Save model files
        joblib.dump(best_model['model'], 'models/monsoon_model_xgboost.pkl')
        joblib.dump(best_model['feature_names'], 'models/feature_names_xgboost.pkl')
        
        print(f"\n🎉 TRAINING COMPLETED!")
        print(f"🏆 Best Model: {best_location}")
        print(f"📈 Accuracy: {best_model['accuracy']:.3f}")
        print(f"💾 Model saved: monsoon_model_xgboost.pkl")
        
    else:
        print("❌ No models were trained successfully")

if __name__ == "__main__":
    import os
    os.makedirs('models', exist_ok=True)
    main()