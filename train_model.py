"""
🌧️ Indian Monsoon Forecasting Model
XGBoost model for predicting monsoon patterns in India
"""

import os
import pandas as pd
import numpy as np
import joblib
import xgboost as xgb
import requests
import logging
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
import warnings
warnings.filterwarnings('ignore')

class NASAPowerData:
    """Enhanced NASA POWER API client for fetching weather data"""
    
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
    # Core weather parameters with descriptions
    PARAMETERS = [
        'PRECTOTCORR',  # Precipitation (mm/day) - Corrected Precipitation
        'T2M',          # Temperature at 2m (°C)
        'RH2M',         # Relative Humidity at 2m (%)
        'WS10M',        # Wind Speed at 10m (m/s)
        'PS',           # Surface Pressure (hPa)
        'T2M_MAX',      # Maximum Temperature at 2m (°C)
        'T2M_MIN',      # Minimum Temperature at 2m (°C)
        'ALLSKY_SFC_SW_DWN'  # All Sky Surface Shortwave Downward Irradiance (MJ/m²/day)
    ]
    
    @classmethod
    def fetch_weather_data(cls, latitude, longitude, days=1460):
        """
        Fetch historical weather data with enhanced error handling and data validation
        
        Args:
            latitude: Latitude of the location
            longitude: Longitude of the location
            days: Number of days of historical data to fetch (default: 1460 ~ 4 years)
            
        Returns:
            pd.DataFrame: Processed weather data or None if failed
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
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
            print(f"🌤️  Fetching weather data for ({latitude}, {longitude})...")
            response = requests.get(cls.BASE_URL, params=params, timeout=120)
            response.raise_for_status()
            
            data = response.json()
            
            # Check if data is available
            if 'properties' not in data or 'parameter' not in data['properties']:
                print("❌ No weather data available for the specified location/period")
                return None
                
            parameter_data = data['properties']['parameter']
            
            # Convert to DataFrame
            dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            records = []
            
            for date in dates:
                try:
                    record = {'date': datetime.strptime(date, '%Y%m%d')}
                    for param in cls.PARAMETERS:
                        value = parameter_data[param].get(date, np.nan)
                        # Handle missing values and NASA's -999 placeholder
                        if value in [-999, None] or pd.isna(value):
                            value = np.nan
                        record[param] = value
                    records.append(record)
                except Exception as e:
                    print(f"⚠️  Error processing date {date}: {str(e)}")
                    continue
            
            if not records:
                print("❌ No valid weather records found")
                return None
                
            df = pd.DataFrame(records)
            
            # Basic data validation
            if len(df) < 30:  # At least one month of data
                print(f"❌ Insufficient data points: {len(df)}")
                return None
                
            # Rename columns to more readable names
            column_mapping = {
                'PRECTOTCORR': 'rainfall',
                'T2M': 'temperature',
                'T2M_MAX': 'max_temperature',
                'T2M_MIN': 'min_temperature',
                'RH2M': 'humidity',
                'WS10M': 'wind_speed',
                'PS': 'pressure',
                'ALLSKY_SFC_SW_DWN': 'solar_radiation'
            }
            
            df = df.rename(columns=column_mapping)
            
            # Basic data cleaning
            df = cls._clean_weather_data(df)
            
            print(f"✅ Successfully fetched {len(df)} days of weather data")
            return df
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {str(e)}")
            return None
        except Exception as e:
            print(f"❌ Error processing weather data: {str(e)}")
            return None
    
    @staticmethod
    def _clean_weather_data(df):
        """Clean and preprocess weather data"""
        # Handle missing values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(method='ffill').fillna(method='bfill')
        
        # Remove any remaining NA rows
        df = df.dropna()
        
        # Add derived features
        df['temp_range'] = df['max_temperature'] - df['min_temperature']
        df['dew_point'] = df['temperature'] - ((100 - df['humidity']) / 5)
        
        return df

def create_monsoon_labels(df):
    """
    Enhanced monsoon labeling with better class balance handling
    Returns DataFrame with 'monsoon_onset' column (0 or 1)
    """
    df = df.copy()
    
    # Basic temporal features
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    df['year'] = df['date'].dt.year
    
    # Indian monsoon season (June to September)
    df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
    
    # Initialize with all zeros
    df['monsoon_onset'] = 0
    
    # Enhanced monsoon criteria
    monsoon_conditions = (
        (df['is_monsoon_season'] == 1) & 
        (df['rainfall'] > 5.0) &          # Significant rainfall
        (df['humidity'] > 75) &           # High humidity
        (df['wind_speed'] > 3) &          # Moderate wind speed
        (df['temperature'] > 22) &        # Warm enough
        (df['solar_radiation'] < 25)      # Cloudy conditions
    )
    
    # Mark monsoon days
    df.loc[monsoon_conditions, 'monsoon_onset'] = 1
    
    # If we still have only one class, use adaptive thresholding
    if df['monsoon_onset'].nunique() < 2:
        # Use a combination of rainfall and humidity
        rainfall_threshold = df['rainfall'].quantile(0.7)
        humidity_threshold = df['humidity'].quantile(0.7)
        
        df['monsoon_onset'] = (
            (df['rainfall'] > rainfall_threshold) & 
            (df['humidity'] > humidity_threshold)
        ).astype(int)
        
        print(f"⚠️  Using adaptive thresholds (rainfall > {rainfall_threshold:.1f}mm, " +
              f"humidity > {humidity_threshold:.1f}%)")
    
    # Focus on transition months (April-October) for training
    train_months = list(range(4, 11))  # April to October
    df = df[df['month'].isin(train_months)].copy()
    
    # Ensure we have both classes
    class_balance = df['monsoon_onset'].value_counts(normalize=True)
    print(f"🎯 Monsoon days: {df['monsoon_onset'].sum()}/{len(df)} " +
          f"({class_balance.get(1, 0)*100:.1f}%)")
    
    return df

def engineer_indian_features(df):
    """Create comprehensive features specific to Indian monsoon patterns"""
    df = df.copy()
    
    # 1. Temporal features
    df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
    # 2. Monsoon progression features
    df['days_since_june1'] = (df['date'] - 
                             pd.to_datetime(df['year'].astype(str) + '-06-01')).dt.days
    df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122
    
    # 3. Rolling statistics
    windows = [3, 7, 14, 30]
    for window in windows:
        # Basic rolling stats
        for col in ['rainfall', 'temperature', 'humidity', 'pressure']:
            df[f'{col}_ma{window}'] = df[col].rolling(window, min_periods=1).mean()
            df[f'{col}_std{window}'] = df[col].rolling(window, min_periods=1).std()
        
        # Rolling sums for rainfall
        df[f'rainfall_sum{window}'] = df['rainfall'].rolling(window, min_periods=1).sum()
        
        # Rolling extremes
        df[f'temp_range_ma{window}'] = df['temp_range'].rolling(window, min_periods=1).mean()
    
    # 4. Lag features
    lags = [1, 2, 3, 7, 14, 30]
    for lag in lags:
        for col in ['rainfall', 'temperature', 'humidity', 'pressure']:
            df[f'{col}_lag{lag}'] = df[col].shift(lag)
    
    # 5. Change features
    for col in ['temperature', 'pressure', 'humidity', 'rainfall']:
        df[f'{col}_change'] = df[col].diff()
        df[f'{col}_change_pct'] = df[col].pct_change() * 100
    
    # 6. Seasonal markers
    df['is_pre_monsoon'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
    df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
    df['is_post_monsoon'] = ((df['month'] >= 10) & (df['month'] <= 11)).astype(int)
    df['is_winter'] = ((df['month'] == 12) | (df['month'] <= 2)).astype(int)
    
    # 7. Weather interactions
    df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
    df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    df['heat_index'] = (
        -42.379 + 2.04901523*df['temperature'] + 10.14333127*df['humidity'] - 
        0.22475541*df['temperature']*df['humidity'] - 6.83783e-3*df['temperature']**2 - 
        5.481717e-2*df['humidity']**2 + 1.22874e-3*df['temperature']**2*df['humidity'] + 
        8.5282e-4*df['temperature']*df['humidity']**2 - 1.99e-6*df['temperature']**2*df['humidity']**2
    )
    
    # 8. Monsoon indices (simplified)
    df['oms_index'] = (df['humidity'] / 100) * (df['rainfall'] + 1)  # OLR-Moisture Stability Index
    df['discomfort_index'] = df['temperature'] - (0.55 - 0.55 * df['humidity']/100) * (df['temperature'] - 14.5)
    
    # 9. Fill any remaining NaNs
    df = df.fillna(method='ffill').fillna(method='bfill').fillna(0)
    df = df.replace([np.inf, -np.inf], 0)
    
    print(f"🔧 Engineered {len(df.columns)} total features")
    return df

def train_xgboost_model(X_train, y_train, X_test, y_test, location_name):
    """Train optimized XGBoost model with cross-validation"""
    print(f"\n🚀 Training XGBoost for {location_name}...")
    
    # Handle class imbalance
    print(f"📊 Class distribution - Monsoon: {y_train.sum()}/{len(y_train)} " +
          f"({y_train.mean()*100:.1f}%)")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Handle class imbalance with SMOTE
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train_scaled, y_train)
    
    # Optimized parameters for Indian monsoon
    params = {
        'max_depth': 6,
        'learning_rate': 0.05,
        'n_estimators': 500,
        'objective': 'binary:logistic',
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'gamma': 0.1,
        'min_child_weight': 3,
        'random_state': 42,
        'n_jobs': -1,
        'eval_metric': 'logloss',
        'use_label_encoder': False
    }
    
    # Train with early stopping
    model = xgb.XGBClassifier(**params)
    model.fit(
        X_train_resampled, 
        y_train_resampled,
        eval_set=[(X_train_scaled, y_train), (X_test_scaled, y_test)],
        early_stopping_rounds=50,
        verbose=50
    )
    
    # Predictions
    y_pred = model.predict(X_test_scaled)
    y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    # Evaluation
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    print(f"\n📊 {location_name} Model Performance:")
    print(f"✅ Accuracy: {accuracy:.3f}")
    print(f"🎯 F1 Score: {f1:.3f}")
    print("\n📝 Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X_train.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n🔝 Top 10 Important Features:")
    print(feature_importance.head(10).to_string(index=False))
    
    return model, accuracy, f1, scaler, feature_importance

def train_model_for_location(lat, lon, location_name):
    """Complete training pipeline with enhanced validation"""
    print(f"\n{'='*80}")
    print(f"🎯 TRAINING: {location_name} ({lat}, {lon})")
    print(f"{'='*80}")
    
    # Fetch data
    df = NASAPowerData.fetch_weather_data(lat, lon, days=1460)  # 4 years of data
    if df is None or len(df) < 100:
        print(f"❌ Insufficient data for {location_name}")
        return None
    
    # Create labels and features
    df = create_monsoon_labels(df)
    df = engineer_indian_features(df)
    
    if len(df) < 50:
        print(f"❌ Not enough data after processing for {location_name}")
        return None
    
    # Select features
    exclude_cols = ['date', 'monsoon_onset', 'year']
    feature_columns = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_columns]
    y = df['monsoon_onset']
    
    # Time-based split (preserve temporal order)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    if len(X_train) == 0 or len(X_test) == 0:
        print(f"❌ Not enough data for train/test split in {location_name}")
        return None
    
    # Train model
    model, accuracy, f1, scaler, feature_importance = train_xgboost_model(
        X_train, y_train, X_test, y_test, location_name
    )
    
    # Prepare model package
    model_data = {
        'model': model,
        'feature_names': feature_columns,
        'location': location_name,
        'coordinates': (lat, lon),
        'accuracy': accuracy,
        'f1_score': f1,
        'training_date': datetime.now().strftime('%Y-%m-%d'),
        'data_points': len(df),
        'feature_importance': feature_importance,
        'scaler': scaler
    }
    
    return model_data

def main():
    """Main training execution for Indian locations with enhanced logging"""
    print("\n" + "="*80)
    print("🚀 ENHANCED INDIAN MONSOON FORECASTING MODEL TRAINING")
    print("📍 Focusing on Key Indian Agricultural Regions")
    print("="*80)
    
    # Major Indian agricultural locations with better coverage
    locations = [
        # Southern India
        ('Kerala - Malabar Coast', 11.8745, 75.3704),
        ('Karnataka - Coastal', 13.3409, 74.7421),
        ('Tamil Nadu - Cauvery Delta', 10.7867, 79.1378),
        
        # Western India
        ('Maharashtra - Konkan', 18.9204, 72.8300),
        ('Gujarat - Saurashtra', 22.2587, 71.1924),
        
        # Northern India
        ('Punjab - Majha', 31.1471, 75.3412),
        ('Haryana - Hisar', 29.1492, 75.7217),
        
        # Eastern India
        ('West Bengal - Gangetic Plain', 22.9868, 87.8550),
        ('Odisha - Coastal', 19.8134, 85.8312),
        
        # North-Eastern India
        ('Assam - Brahmaputra Valley', 26.2006, 92.9376),
        ('Meghalaya - Khasi Hills', 25.4670, 91.3662)
    ]
    
    trained_models = {}
    
    for location_name, lat, lon in locations:
        try:
            model_data = train_model_for_location(lat, lon, location_name)
            if model_data:
                trained_models[location_name] = model_data
                print(f"\n✅ Successfully trained model for {location_name}")
        except Exception as e:
            print(f"\n❌ Error training model for {location_name}: {str(e)}")
            continue
    
    # Save the best model
    if trained_models:
        # Select model with highest F1 score (better for imbalanced data)
        best_location = max(
            trained_models.keys(), 
            key=lambda x: trained_models[x]['f1_score']
        )
        best_model = trained_models[best_location]
        
        # Create models directory if it doesn't exist
        os.makedirs('models', exist_ok=True)
        
        # Save model files
        model_path = 'models/monsoon_model_xgboost.pkl'
        feature_path = 'models/feature_names_xgboost.pkl'
        scaler_path = 'models/scaler.pkl'
        
        joblib.dump(best_model['model'], model_path)
        joblib.dump(best_model['feature_names'], feature_path)
        joblib.dump(best_model['scaler'], scaler_path)
        
        # Save feature importance
        best_model['feature_importance'].to_csv('models/feature_importance.csv', index=False)
        
        print("\n" + "="*80)
        print("🎉 TRAINING COMPLETED SUCCESSFULLY!")
        print("="*80)
        print(f"🏆 Best Model: {best_location}")
        print(f"📈 Accuracy: {best_model['accuracy']:.3f}")
        print(f"🎯 F1 Score: {best_model['f1_score']:.3f}")
        print(f"📅 Trained on: {best_model['training_date']}")
        print(f"💾 Model saved to: {model_path}")
        print("="*80)
        
        # Print top features
        print("\n🔝 Top 10 Most Important Features:")
        print(best_model['feature_importance'].head(10).to_string(index=False))
        
    else:
        print("\n❌ No models were trained successfully")

if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('training.log')
        ]
    )
    
    # Create models directory if it doesn't exist
    os.makedirs('models', exist_ok=True)
    
    # Run main training
    main()