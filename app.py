"""
🚀 INDIAN MONSOON FORECASTING API
Complete Flask backend with NASA POWER integration
"""

# from flask import Flask, request, jsonify, send_from_directory
# from flask_cors import CORS
# from datetime import datetime, timedelta
# import joblib
# import pandas as pd
# import numpy as np
# import requests
# import os
# import xgboost as xgb
# from location_data import get_countries, get_states, get_cities, get_popular_regions

# app = Flask(__name__)
# CORS(app)

# # Try to load optimized model
# try:
#     model = joblib.load('models/monsoon_model_xgboost.pkl')
#     feature_names = joblib.load('models/feature_names_xgboost.pkl')
#     print("🚀 OPTIMIZED XGBoost Model loaded successfully!")
#     print(f"📊 Model expects {len(feature_names)} features")
# except Exception as e:
#     print(f"⚠ Model loading error: {e}")
#     print("💡 Please run train_model.py first")
#     model = None
#     feature_names = []

# class NASAPowerAPI:
#     """NASA POWER API for Indian locations"""
    
#     BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
#     PARAMETERS = [
#         'PRECTOTCORR',  # Precipitation
#         'T2M',          # Temperature
#         'RH2M',         # Humidity
#         'WS10M',        # Wind Speed
#         'PS',           # Pressure
#     ]
    
#     @classmethod
#     def fetch_clean_data(cls, latitude, longitude, days=60):
#         """Fetch and clean NASA POWER data"""
#         end_date = datetime.now()
#         start_date = end_date - timedelta(days=days)
        
#         params = {
#             'parameters': ','.join(cls.PARAMETERS),
#             'community': 'ag',
#             'longitude': longitude,
#             'latitude': latitude,
#             'start': start_date.strftime('%Y%m%d'),
#             'end': end_date.strftime('%Y%m%d'),
#             'format': 'JSON'
#         }
        
#         try:
#             print(f"📡 Fetching {days} days of data for ({latitude}, {longitude})...")
#             response = requests.get(cls.BASE_URL, params=params, timeout=30)
#             response.raise_for_status()
            
#             data = response.json()
            
#             if 'properties' not in data or 'parameter' not in data['properties']:
#                 print("❌ No valid data in response")
#                 return None
                
#             parameter_data = data['properties']['parameter']
            
#             if cls.PARAMETERS[0] not in parameter_data:
#                 print("❌ No precipitation data available")
#                 return None
                
#             dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            
#             if not dates:
#                 print("❌ No dates in response")
#                 return None
            
#             records = []
            
#             for date in dates:
#                 record = {'date': datetime.strptime(date, '%Y%m%d')}
                
#                 for param in cls.PARAMETERS:
#                     value = parameter_data[param].get(date, np.nan)
                    
#                     # Handle NASA POWER missing values
#                     if value in [-999, None, '']:
#                         value = np.nan
                    
#                     record[param] = value
                
#                 records.append(record)
            
#             df = pd.DataFrame(records)
            
#             # Rename columns
#             column_mapping = {
#                 'PRECTOTCORR': 'rainfall',
#                 'T2M': 'temperature',
#                 'RH2M': 'humidity',
#                 'WS10M': 'wind_speed',
#                 'PS': 'pressure',
#             }
            
#             df = df.rename(columns=column_mapping)
            
#             # Data quality report
#             print(f"✅ Data fetched: {len(df)} records")
            
#             # Clean data
#             df = cls.clean_dataframe(df)
            
#             return df
            
#         except Exception as e:
#             print(f"❌ NASA POWER API error: {e}")
#             return None
    
#     @staticmethod
#     def clean_dataframe(df):
#         """Clean and fill missing values"""
#         df = df.copy()
        
#         # Fill missing values
#         for col in ['temperature', 'humidity', 'pressure', 'wind_speed']:
#             if col in df.columns:
#                 df[col] = df[col].ffill().bfill()
                
#                 # Reasonable defaults for India
#                 if col == 'temperature':
#                     df[col] = df[col].fillna(27.0)
#                 elif col == 'humidity':
#                     df[col] = df[col].fillna(65.0)
#                 elif col == 'pressure':
#                     df[col] = df[col].fillna(101.3)
#                 elif col == 'wind_speed':
#                     df[col] = df[col].fillna(3.0)
        
#         # For rainfall, 0 is reasonable for missing
#         if 'rainfall' in df.columns:
#             df['rainfall'] = df['rainfall'].fillna(0)
        
#         return df

# def create_prediction_features(df):
#     """Create features for prediction"""
#     df = df.copy()
    
#     # Ensure date is datetime
#     df['date'] = pd.to_datetime(df['date'])
#     df = df.sort_values('date').reset_index(drop=True)
    
#     # 1. Basic temporal features
#     df['month'] = df['date'].dt.month
#     df['day_of_year'] = df['date'].dt.dayofyear
#     df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
#     df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
#     # 2. Indian monsoon progression
#     df['days_since_june1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-06-01')).dt.days
#     df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122
    
#     # 3. Rolling statistics
#     windows = [3, 7, 14]
#     for window in windows:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
#         if 'temperature' in df.columns:
#             df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
#         if 'humidity' in df.columns:
#             df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
    
#     # 4. Lag features
#     lags = [1, 2, 3, 7]
#     for lag in lags:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
#         if 'temperature' in df.columns:
#             df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
#         if 'humidity' in df.columns:
#             df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
    
#     # 5. Change features
#     if 'temperature' in df.columns:
#         df['temperature_change'] = df['temperature'].diff()
#     if 'pressure' in df.columns:
#         df['pressure_change'] = df['pressure'].diff()
#     if 'humidity' in df.columns:
#         df['humidity_change'] = df['humidity'].diff()
    
#     # 6. Indian seasonal markers
#     df['is_pre_monsoon'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
#     df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
#     df['is_post_monsoon'] = ((df['month'] >= 10) & (df['month'] <= 12)).astype(int)
    
#     # 7. Weather interactions
#     df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
#     df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    
#     # 8. Cumulative rainfall
#     df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
#     df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    
#     # Fill NaN values
#     df = df.ffill().bfill().fillna(0)
#     df = df.replace([np.inf, -np.inf], 0)
    
#     return df

# def generate_farming_advice(probability, month, location_name, current_weather):
#     """Generate contextual farming advice"""
    
#     # Determine season
#     if month in [6, 7, 8, 9]:
#         season = "Southwest Monsoon Season"
#         season_context = "🌧️ Peak monsoon period (June-September)"
#     elif month in [3, 4, 5]:
#         season = "Pre-Monsoon Season"
#         season_context = "☀️ Pre-monsoon period - monsoon onset expected soon"
#     elif month in [10, 11]:
#         season = "Post-Monsoon/Northeast Monsoon"
#         season_context = "🍂 Post-monsoon period - retreating monsoon"
#     else:
#         season = "Winter Season"
#         season_context = "❄️ Winter period - monsoon inactive"
    
#     # Generate advice based on probability
#     if probability >= 0.7:
#         level = "HIGH"
#         message = f"Strong monsoon activity predicted for {location_name}!"
#         advice = "Prepare for significant rainfall. Ensure proper drainage systems are in place."
#         crops = ["Rice", "Maize", "Cotton", "Sugarcane", "Groundnut", "Soybean"]
#         actions = [
#             "🌱 Plant water-intensive crops like rice and sugarcane",
#             "🚜 Prepare fields with proper drainage channels",
#             "💧 Install water harvesting systems to capture excess rainfall",
#             "🔧 Check irrigation equipment for monsoon season",
#             "📦 Store seeds in waterproof containers",
#             "🛡️ Apply preventive fungicides to protect crops from excess moisture"
#         ]
#         timeline = "Next 7-14 days - Immediate preparation recommended"
#         risk_level = "Low risk of drought, prepare for potential flooding"
        
#     elif probability >= 0.5:
#         level = "MEDIUM HIGH"
#         message = f"Moderate to high monsoon activity expected in {location_name}."
#         advice = "Good conditions for most crops. Monitor weather closely."
#         crops = ["Rice", "Cotton", "Maize", "Pulses", "Vegetables", "Millets"]
#         actions = [
#             "🌾 Plant medium water-requirement crops",
#             "📊 Monitor soil moisture levels regularly",
#             "🌡️ Track temperature and humidity changes",
#             "💧 Maintain balanced irrigation schedules",
#             "🌿 Plant cover crops to prevent soil erosion",
#             "📅 Plan staggered planting for continuous harvest"
#         ]
#         timeline = "Next 14-21 days - Good planting window"
#         risk_level = "Moderate - balanced conditions expected"
        
#     elif probability >= 0.3:
#         level = "MEDIUM"
#         message = f"Uncertain monsoon patterns predicted for {location_name}."
#         advice = "Exercise caution. Opt for drought-resistant crops and maintain irrigation readiness."
#         crops = ["Millets", "Sorghum", "Groundnut", "Pulses", "Cotton"]
#         actions = [
#             "🏜️ Focus on drought-resistant crop varieties",
#             "💦 Ensure irrigation systems are fully operational",
#             "🌱 Use drip irrigation for water efficiency",
#             "🛢️ Build water storage capacity",
#             "📈 Diversify crop portfolio to manage risk",
#             "🔬 Consider soil moisture retention techniques"
#         ]
#         timeline = "Next 21-30 days - Exercise caution"
#         risk_level = "Moderate to High - prepare for variable conditions"
        
#     else:
#         level = "LOW"
#         message = f"Low monsoon probability for {location_name}. Drought conditions possible."
#         advice = "Critical: Prioritize drought-resistant crops and water conservation."
#         crops = ["Millets", "Sorghum", "Groundnut", "Chickpea", "Sesame"]
#         actions = [
#             "🌵 Plant only drought-resistant crops",
#             "💧 Implement strict water conservation measures",
#             "🚰 Maximize irrigation efficiency with drip systems",
#             "🌾 Reduce crop area to match water availability",
#             "📊 Monitor groundwater levels closely",
#             "🔄 Consider crop insurance for risk management",
#             "🌱 Use mulching to retain soil moisture"
#         ]
#         timeline = "Immediate action required - next 7 days"
#         risk_level = "HIGH - Drought conditions likely"
    
#     return {
#         "level": level,
#         "message": message,
#         "advice": advice,
#         "crops": crops,
#         "actions": actions,
#         "season": season,
#         "season_context": season_context,
#         "timeline": timeline,
#         "risk_level": risk_level
#     }

# # API Routes

# @app.route('/')
# def home():
#     """Serve the HTML dashboard"""
#     return send_from_directory('.', 'index.html')

# @app.route('/api/health', methods=['GET'])
# def health_check():
#     """API health check"""
#     return jsonify({
#         'status': 'online',
#         'model_loaded': model is not None,
#         'features': len(feature_names) if feature_names else 0,
#         'timestamp': datetime.now().isoformat()
#     })

# @app.route('/api/locations/countries', methods=['GET'])
# def get_countries_route():
#     """Get available countries"""
#     try:
#         countries = get_countries()
#         return jsonify({'countries': countries})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/states/<country>', methods=['GET'])
# def get_states_route(country):
#     """Get states for a country"""
#     try:
#         states = get_states(country)
#         return jsonify({'states': states})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/cities/<country>/<state>', methods=['GET'])
# def get_cities_route(country, state):
#     """Get cities for a state"""
#     try:
#         cities = get_cities(country, state)
#         return jsonify({'cities': cities})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/popular', methods=['GET'])
# def get_popular_route():
#     """Get popular agricultural regions"""
#     try:
#         regions = get_popular_regions()
#         # Add country field for consistency
#         for region in regions:
#             region['country'] = 'India'
#         return jsonify({'regions': regions})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/forecast', methods=['POST'])
# def get_forecast():
#     """Get monsoon forecast for a location"""
#     try:
#         data = request.json
#         latitude = float(data.get('latitude'))
#         longitude = float(data.get('longitude'))
#         location_name = data.get('location_name', 'Unknown Location')
        
#         print(f"\n🎯 Forecast request: {location_name} ({latitude}, {longitude})")
        
#         # Check if model is loaded
#         if model is None or not feature_names:
#             return jsonify({
#                 'error': 'Model not loaded. Please train the model first by running train_model.py'
#             }), 503
        
#         # Fetch NASA POWER data
#         df = NASAPowerAPI.fetch_clean_data(latitude, longitude, days=60)
        
#         if df is None or len(df) < 10:
#             return jsonify({
#                 'error': 'Unable to fetch sufficient weather data for this location'
#             }), 500
        
#         # Create features
#         df_features = create_prediction_features(df)
        
#         # Get most recent data point for prediction
#         latest_data = df_features.iloc[-1:].copy()
        
#         # Ensure all required features are present
#         missing_features = set(feature_names) - set(latest_data.columns)
#         if missing_features:
#             print(f"⚠️ Missing features: {missing_features}")
#             for feature in missing_features:
#                 latest_data[feature] = 0
        
#         # Select only the features used by the model
#         X_pred = latest_data[feature_names]
        
#         # Make prediction
#         prediction = model.predict(X_pred)[0]
#         probability = model.predict_proba(X_pred)[0][1]
        
#         print(f"📊 Prediction: {prediction}, Probability: {probability:.3f}")
        
#         # Get current weather from latest data
#         latest_raw = df.iloc[-1]
#         current_weather = {
#             'temperature': f"{latest_raw['temperature']:.1f}°C",
#             'humidity': f"{latest_raw['humidity']:.1f}%",
#             'rainfall': f"{latest_raw['rainfall']:.1f}mm",
#             'wind_speed': f"{latest_raw['wind_speed']:.1f}m/s"
#         }
        
#         # Determine confidence level
#         if probability >= 0.8 or probability <= 0.2:
#             confidence = "HIGH"
#         elif probability >= 0.6 or probability <= 0.4:
#             confidence = "MEDIUM"
#         else:
#             confidence = "LOW"
        
#         # Generate farming advice
#         current_month = datetime.now().month
#         advice = generate_farming_advice(probability, current_month, location_name, current_weather)
        
#         # Prepare response
#         response = {
#             'success': True,
#             'location': {
#                 'name': location_name,
#                 'latitude': latitude,
#                 'longitude': longitude,
#                 'coordinates': f"{latitude:.4f}, {longitude:.4f}"
#             },
#             'forecast': {
#                 'prediction': int(prediction),
#                 'monsoon_probability': float(probability),
#                 'confidence': confidence,
#                 'forecast_date': datetime.now().isoformat()
#             },
#             'current_weather': current_weather,
#             'advice': advice,
#             'data_quality': {
#                 'records_used': len(df),
#                 'data_source': 'NASA POWER Satellite',
#                 'model': 'XGBoost Optimized',
#                 'last_update': df['date'].max().strftime('%Y-%m-%d')
#             }
#         }
        
#         print(f"✅ Forecast generated successfully for {location_name}")
#         return jsonify(response)
        
#     except Exception as e:
#         print(f"❌ Error generating forecast: {e}")
#         import traceback
#         traceback.print_exc()
#         return jsonify({
#             'error': f'Error generating forecast: {str(e)}'
#         }), 500

# if __name__ == '__main__':
#     print("\n" + "="*60)
#     print("🌧️ INDIAN MONSOON FORECASTING API")
#     print("="*60)
#     print("🚀 Starting Flask server...")
#     print("📡 API will be available at: http://localhost:5000")
#     print("🌐 Open your browser and navigate to: http://localhost:5000")
#     print("="*60 + "\n")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)
"""
🚀 AI-DRIVEN MONSOON FORECASTING API
Future date predictions for farmers with multi-day forecasts
"""
# //---------version2-------------//


# from flask import Flask, request, jsonify, send_from_directory
# from flask_cors import CORS
# from datetime import datetime, timedelta
# import joblib
# import pandas as pd
# import numpy as np
# import requests
# import os
# import xgboost as xgb
# from location_data import get_countries, get_states, get_cities, get_popular_regions

# app = Flask(__name__)
# CORS(app)

# # Set random seed for reproducibility but allow variation
# np.random.seed(None)

# # Load trained model
# try:
#     model = joblib.load('models/monsoon_model_xgboost.pkl')
#     feature_names = joblib.load('models/feature_names_xgboost.pkl')
#     print("🚀 XGBoost Model loaded successfully!")
#     print(f"📊 Model expects {len(feature_names)} features")
# except Exception as e:
#     print(f"⚠ Model loading error: {e}")
#     print("💡 Please run train_model.py first")
#     model = None
#     feature_names = []

# class NASAPowerAPI:
#     """NASA POWER API for weather data"""
    
#     BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
#     PARAMETERS = [
#         'PRECTOTCORR',  # Precipitation
#         'T2M',          # Temperature
#         'RH2M',         # Humidity
#         'WS10M',        # Wind Speed
#         'PS',           # Pressure
#     ]
    
#     @classmethod
#     def fetch_clean_data(cls, latitude, longitude, days=180):
#         """Fetch historical data for predictions"""
#         end_date = datetime.now()
#         start_date = end_date - timedelta(days=days)
        
#         params = {
#             'parameters': ','.join(cls.PARAMETERS),
#             'community': 'ag',
#             'longitude': longitude,
#             'latitude': latitude,
#             'start': start_date.strftime('%Y%m%d'),
#             'end': end_date.strftime('%Y%m%d'),
#             'format': 'JSON'
#         }
        
#         try:
#             print(f"📡 Fetching {days} days of data...")
#             response = requests.get(cls.BASE_URL, params=params, timeout=30)
#             response.raise_for_status()
            
#             data = response.json()
            
#             if 'properties' not in data or 'parameter' not in data['properties']:
#                 return None
                
#             parameter_data = data['properties']['parameter']
            
#             if cls.PARAMETERS[0] not in parameter_data:
#                 return None
                
#             dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            
#             if not dates:
#                 return None
            
#             records = []
            
#             for date in dates:
#                 record = {'date': datetime.strptime(date, '%Y%m%d')}
                
#                 for param in cls.PARAMETERS:
#                     value = parameter_data[param].get(date, np.nan)
#                     if value in [-999, None, '']:
#                         value = np.nan
#                     record[param] = value
                
#                 records.append(record)
            
#             df = pd.DataFrame(records)
            
#             column_mapping = {
#                 'PRECTOTCORR': 'rainfall',
#                 'T2M': 'temperature',
#                 'RH2M': 'humidity',
#                 'WS10M': 'wind_speed',
#                 'PS': 'pressure',
#             }
            
#             df = df.rename(columns=column_mapping)
#             df = cls.clean_dataframe(df)
            
#             return df
            
#         except Exception as e:
#             print(f"❌ NASA POWER API error: {e}")
#             return None
    
#     @staticmethod
#     def clean_dataframe(df):
#         """Clean and fill missing values"""
#         df = df.copy()
        
#         for col in ['temperature', 'humidity', 'pressure', 'wind_speed']:
#             if col in df.columns:
#                 df[col] = df[col].interpolate(method='linear').ffill().bfill()
                
#                 if col == 'temperature':
#                     df[col] = df[col].fillna(27.0)
#                 elif col == 'humidity':
#                     df[col] = df[col].fillna(65.0)
#                 elif col == 'pressure':
#                     df[col] = df[col].fillna(101.3)
#                 elif col == 'wind_speed':
#                     df[col] = df[col].fillna(3.0)
        
#         if 'rainfall' in df.columns:
#             df['rainfall'] = df['rainfall'].fillna(0)
        
#         return df

# def create_prediction_features(df):
#     """Create features for prediction"""
#     df = df.copy()
#     df['date'] = pd.to_datetime(df['date'])
#     df = df.sort_values('date').reset_index(drop=True)
    
#     # Temporal features
#     df['month'] = df['date'].dt.month
#     df['day_of_year'] = df['date'].dt.dayofyear
#     df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
#     df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
#     # Monsoon progression
#     df['days_since_june1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-06-01')).dt.days
#     df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122
    
#     # Rolling statistics
#     windows = [3, 7, 14]
#     for window in windows:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
#         if 'temperature' in df.columns:
#             df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
#         if 'humidity' in df.columns:
#             df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
    
#     # Lag features
#     lags = [1, 2, 3, 7]
#     for lag in lags:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
#         if 'temperature' in df.columns:
#             df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
#         if 'humidity' in df.columns:
#             df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
    
#     # Change features
#     if 'temperature' in df.columns:
#         df['temperature_change'] = df['temperature'].diff()
#     if 'pressure' in df.columns:
#         df['pressure_change'] = df['pressure'].diff()
#     if 'humidity' in df.columns:
#         df['humidity_change'] = df['humidity'].diff()
    
#     # Seasonal markers
#     df['is_pre_monsoon'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
#     df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
#     df['is_post_monsoon'] = ((df['month'] >= 10) & (df['month'] <= 12)).astype(int)
    
#     # Weather interactions
#     df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
#     df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    
#     # Cumulative rainfall
#     df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
#     df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    
#     df = df.ffill().bfill().fillna(0)
#     df = df.replace([np.inf, -np.inf], 0)
    
#     return df

# def simulate_future_weather(df_historical, future_date):
#     """Simulate realistic future weather based on historical patterns"""
#     current_month = future_date.month
    
#     # Get historical data for same month from last 3 years
#     same_month_historical = df_historical[df_historical['date'].dt.month == current_month]
    
#     if len(same_month_historical) == 0:
#         # Fallback to overall averages
#         same_month_historical = df_historical.tail(30)
    
#     # Calculate statistics
#     stats = {
#         'temperature': {
#             'mean': same_month_historical['temperature'].mean(),
#             'std': same_month_historical['temperature'].std()
#         },
#         'humidity': {
#             'mean': same_month_historical['humidity'].mean(),
#             'std': same_month_historical['humidity'].std()
#         },
#         'pressure': {
#             'mean': same_month_historical['pressure'].mean(),
#             'std': same_month_historical['pressure'].std()
#         },
#         'wind_speed': {
#             'mean': same_month_historical['wind_speed'].mean(),
#             'std': same_month_historical['wind_speed'].std()
#         },
#         'rainfall': {
#             'mean': same_month_historical['rainfall'].mean(),
#             'std': same_month_historical['rainfall'].std()
#         }
#     }
    
#     # Generate realistic values with natural variation
#     simulated = {}
#     for param in ['temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']:
#         mean = stats[param]['mean']
#         std = stats[param]['std'] if stats[param]['std'] > 0 else mean * 0.1
        
#         # Add day-to-day variation
#         value = np.random.normal(mean, std * 0.5)
        
#         # Apply realistic constraints
#         if param == 'temperature':
#             value = max(0, min(50, value))
#         elif param == 'humidity':
#             value = max(10, min(100, value))
#         elif param == 'pressure':
#             value = max(90, min(110, value))
#         elif param == 'wind_speed':
#             value = max(0, min(20, value))
#         elif param == 'rainfall':
#             value = max(0, value)
        
#         simulated[param] = value
    
#     return simulated

# def predict_future_dates_ADVANCED(df_historical, target_date, model, feature_names):
#     """Advanced prediction with realistic weather simulation"""
    
#     print(f"\n🔮 ADVANCED PREDICTION ENGINE")
#     print(f"   Historical data: {len(df_historical)} days")
#     print(f"   Target date: {target_date.strftime('%Y-%m-%d')}")
    
#     # Prepare historical features
#     df_features = create_prediction_features(df_historical.copy())
    
#     predictions = []
#     current_date = df_historical['date'].max()
#     days_to_predict = (target_date - current_date).days
    
#     print(f"   Predicting {days_to_predict} days ahead...\n")
    
#     # Create evolving dataframe
#     evolving_df = df_features.copy()
    
#     for day_offset in range(1, days_to_predict + 1):
#         future_date = current_date + timedelta(days=day_offset)
        
#         # CRITICAL: Simulate realistic future weather
#         simulated_weather = simulate_future_weather(df_historical, future_date)
        
#         # Create new row with simulated weather
#         new_row = {
#             'date': future_date,
#             'temperature': simulated_weather['temperature'],
#             'humidity': simulated_weather['humidity'],
#             'pressure': simulated_weather['pressure'],
#             'wind_speed': simulated_weather['wind_speed'],
#             'rainfall': simulated_weather['rainfall']
#         }
        
#         # Add to evolving dataframe
#         new_df = pd.DataFrame([new_row])
#         evolving_df = pd.concat([evolving_df, new_df], ignore_index=True)
        
#         # Recalculate ALL features with new data
#         evolving_df = create_prediction_features(evolving_df)
        
#         # Get the latest row with all features
#         latest_row = evolving_df.iloc[-1]
        
#         # Make prediction
#         try:
#             X_pred = pd.DataFrame([latest_row[feature_names]])
            
#             # Get prediction probabilities
#             prob = model.predict_proba(X_pred)[0][1]
#             pred = model.predict(X_pred)[0]
            
#             predictions.append({
#                 'date': future_date,
#                 'probability': float(prob),
#                 'prediction': int(pred),
#                 'weather': simulated_weather
#             })
            
#             print(f"   Day {day_offset:2d} ({future_date.strftime('%b %d')}): "
#                   f"{prob*100:5.1f}% | "
#                   f"Temp:{simulated_weather['temperature']:.1f}°C | "
#                   f"Rain:{simulated_weather['rainfall']:.1f}mm | "
#                   f"Humid:{simulated_weather['humidity']:.1f}%")
            
#         except Exception as e:
#             print(f"   ⚠️  Error on day {day_offset}: {e}")
#             continue
    
#     print(f"\n✅ Generated {len(predictions)} predictions")
#     return predictions

# def generate_farming_advice(probability, month, location_name, forecast_date, days_ahead):
#     """Generate farming advice based on prediction"""
    
#     # Determine season
#     if month in [6, 7, 8, 9]:
#         season = "Southwest Monsoon Season"
#         season_context = f"🌧️ Peak monsoon period (June-September) - Forecast for {days_ahead} days ahead"
#     elif month in [3, 4, 5]:
#         season = "Pre-Monsoon Season"
#         season_context = f"☀️ Pre-monsoon period - Monsoon onset prediction for {days_ahead} days ahead"
#     elif month in [10, 11]:
#         season = "Post-Monsoon/Northeast Monsoon"
#         season_context = f"🍂 Post-monsoon period - Forecast for {days_ahead} days ahead"
#     else:
#         season = "Winter Season"
#         season_context = f"❄️ Winter period - Forecast for {days_ahead} days ahead"
    
#     if probability >= 0.7:
#         level = "HIGH"
#         message = f"Strong monsoon activity predicted for {location_name} on {forecast_date}!"
#         advice = "Heavy rainfall expected. Prepare drainage, protect crops from excess water."
#         crops = ["Rice", "Maize", "Cotton", "Sugarcane", "Groundnut", "Soybean"]
#         actions = [
#             "🌱 Perfect time for planting water-intensive crops",
#             "🚜 Ensure proper field drainage to prevent waterlogging",
#             "💧 Set up rainwater harvesting systems",
#             "🔧 Inspect irrigation equipment before monsoon arrives",
#             "📦 Protect stored seeds from moisture",
#             "🛡️ Apply preventive fungicides for crop protection"
#         ]
#         timeline = f"Prepare immediately - monsoon expected in {days_ahead} days"
#         risk_level = "Low drought risk, prepare for potential flooding"
        
#     elif probability >= 0.5:
#         level = "MEDIUM HIGH"
#         message = f"Moderate to high monsoon activity expected in {location_name} by {forecast_date}."
#         advice = "Good conditions predicted. Plan crop activities accordingly."
#         crops = ["Rice", "Cotton", "Maize", "Pulses", "Vegetables", "Millets"]
#         actions = [
#             "🌾 Good window for planting medium water-requirement crops",
#             "📊 Start soil preparation now",
#             "🌡️ Monitor weather updates daily",
#             "💧 Prepare irrigation as backup",
#             "🌿 Consider staggered planting",
#             "📅 Plan harvesting schedule for current crops"
#         ]
#         timeline = f"Start preparation now - activity expected in {days_ahead} days"
#         risk_level = "Moderate - balanced conditions predicted"
        
#     elif probability >= 0.3:
#         level = "MEDIUM"
#         message = f"Uncertain monsoon patterns predicted for {location_name} around {forecast_date}."
#         advice = "Exercise caution. Maintain irrigation readiness as backup."
#         crops = ["Millets", "Sorghum", "Groundnut", "Pulses", "Cotton"]
#         actions = [
#             "🏜️ Consider drought-resistant varieties as backup",
#             "💦 Ensure irrigation systems are operational",
#             "🌱 Use drip irrigation for efficiency",
#             "🛢️ Build water storage capacity",
#             "📈 Diversify crop portfolio",
#             "🔬 Test soil moisture regularly"
#         ]
#         timeline = f"Prepare for uncertainty over next {days_ahead} days"
#         risk_level = "Moderate to High - prepare for variable conditions"
        
#     else:
#         level = "LOW"
#         message = f"Low monsoon probability for {location_name} on {forecast_date}. Dry conditions likely."
#         advice = "Critical: Prioritize drought management strategies."
#         crops = ["Millets", "Sorghum", "Groundnut", "Chickpea", "Sesame"]
#         actions = [
#             "🌵 Plant only drought-resistant crops",
#             "💧 Implement water conservation measures NOW",
#             "🚰 Maximize drip irrigation efficiency",
#             "🌾 Reduce planted area to match water availability",
#             "📊 Monitor groundwater levels",
#             "🔄 Consider crop insurance",
#             "🌱 Apply mulching to retain soil moisture"
#         ]
#         timeline = f"Immediate action required - dry period ahead ({days_ahead} days)"
#         risk_level = "HIGH - Drought conditions very likely"
    
#     return {
#         "level": level,
#         "message": message,
#         "advice": advice,
#         "crops": crops,
#         "actions": actions,
#         "season": season,
#         "season_context": season_context,
#         "timeline": timeline,
#         "risk_level": risk_level
#     }

# # API Routes

# @app.route('/')
# def home():
#     return send_from_directory('.', 'index.html')

# @app.route('/api/health', methods=['GET'])
# def health_check():
#     return jsonify({
#         'status': 'online',
#         'model_loaded': model is not None,
#         'features': len(feature_names) if feature_names else 0,
#         'timestamp': datetime.now().isoformat()
#     })

# @app.route('/api/locations/countries', methods=['GET'])
# def get_countries_route():
#     try:
#         countries = get_countries()
#         return jsonify({'countries': countries})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/states/<country>', methods=['GET'])
# def get_states_route(country):
#     try:
#         states = get_states(country)
#         return jsonify({'states': states})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/cities/<country>/<state>', methods=['GET'])
# def get_cities_route(country, state):
#     try:
#         cities = get_cities(country, state)
#         return jsonify({'cities': cities})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/popular', methods=['GET'])
# def get_popular_route():
#     try:
#         regions = get_popular_regions()
#         for region in regions:
#             region['country'] = 'India'
#         return jsonify({'regions': regions})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/forecast', methods=['POST'])
# def get_forecast():
#     """Get monsoon forecast - ADVANCED VERSION"""
#     try:
#         data = request.json
#         latitude = float(data.get('latitude'))
#         longitude = float(data.get('longitude'))
#         location_name = data.get('location_name', 'Unknown Location')
#         forecast_days = int(data.get('forecast_days', 7))
        
#         print(f"\n{'='*70}")
#         print(f"🎯 FORECAST REQUEST")
#         print(f"   Location: {location_name} ({latitude}°N, {longitude}°E)")
#         print(f"   Days ahead: {forecast_days}")
#         print(f"{'='*70}")
        
#         if model is None or not feature_names:
#             return jsonify({
#                 'error': 'Model not loaded. Please train the model first.'
#             }), 503
        
#         # Fetch historical data
#         df = NASAPowerAPI.fetch_clean_data(latitude, longitude, days=180)
        
#         if df is None or len(df) < 60:
#             return jsonify({
#                 'error': 'Unable to fetch sufficient weather data'
#             }), 500
        
#         print(f"✅ Fetched {len(df)} days of historical data")
        
#         # Calculate target date
#         target_date = datetime.now() + timedelta(days=forecast_days)
        
#         # Use ADVANCED prediction
#         future_predictions = predict_future_dates_ADVANCED(df, target_date, model, feature_names)
        
#         if not future_predictions:
#             return jsonify({'error': 'Unable to generate forecast'}), 500
        
#         # Get target date prediction
#         target_prediction = future_predictions[-1]
#         probability = target_prediction['probability']
        
#         # Get current weather
#         latest_data = df.iloc[-1]
#         current_weather = {
#             'temperature': f"{latest_data['temperature']:.1f}°C",
#             'humidity': f"{latest_data['humidity']:.1f}%",
#             'rainfall': f"{latest_data['rainfall']:.1f}mm",
#             'wind_speed': f"{latest_data['wind_speed']:.1f}m/s",
#             'date': latest_data['date'].strftime('%Y-%m-%d')
#         }
        
#         # Confidence level
#         if probability >= 0.75 or probability <= 0.25:
#             confidence = "HIGH"
#         elif probability >= 0.60 or probability <= 0.40:
#             confidence = "MEDIUM"
#         else:
#             confidence = "LOW"
        
#         # Generate advice
#         advice = generate_farming_advice(
#             probability, 
#             target_date.month, 
#             location_name,
#             target_date.strftime('%B %d, %Y'),
#             forecast_days
#         )
        
#         # Create 7-day forecast summary
#         daily_forecast = []
#         step = max(1, len(future_predictions) // 7)
#         for i in range(0, len(future_predictions), step):
#             if len(daily_forecast) >= 7:
#                 break
#             pred = future_predictions[i]
#             daily_forecast.append({
#                 'date': pred['date'].strftime('%Y-%m-%d'),
#                 'day': pred['date'].strftime('%a'),
#                 'probability': round(pred['probability'] * 100, 1),
#                 'prediction': 'Rain Likely' if pred['prediction'] == 1 else 'Dry'
#             })
        
#         response = {
#             'success': True,
#             'location': {
#                 'name': location_name,
#                 'latitude': latitude,
#                 'longitude': longitude
#             },
#             'forecast': {
#                 'target_date': target_date.strftime('%Y-%m-%d'),
#                 'days_ahead': forecast_days,
#                 'monsoon_probability': float(probability),
#                 'prediction': 'Rain Likely' if target_prediction['prediction'] == 1 else 'Dry Conditions',
#                 'confidence': confidence,
#                 'forecast_generated': datetime.now().isoformat()
#             },
#             'daily_forecast': daily_forecast,
#             'current_weather': current_weather,
#             'advice': advice,
#             'data_quality': {
#                 'historical_records': len(df),
#                 'data_source': 'NASA POWER Satellite',
#                 'model': 'XGBoost AI',
#                 'last_data_date': df['date'].max().strftime('%Y-%m-%d')
#             }
#         }
        
#         print(f"\n{'='*70}")
#         print(f"✅ FORECAST COMPLETE")
#         print(f"   Target probability: {probability*100:.1f}%")
#         print(f"   Confidence: {confidence}")
#         print(f"{'='*70}\n")
        
#         return jsonify(response)
        
#     except Exception as e:
#         print(f"\n❌ ERROR: {e}")
#         import traceback
#         traceback.print_exc()
#         return jsonify({'error': f'Error generating forecast: {str(e)}'}), 500

# if __name__ == '__main__':
#     print("\n" + "="*70)
#     print("🌧️  AI-DRIVEN MONSOON FORECASTING API")
#     print("     ADVANCED WEATHER SIMULATION ENGINE")
#     print("="*70)
#     print("🚀 Starting Flask server...")
#     print("📡 API: http://localhost:5000")
#     print("🌐 Dashboard: http://localhost:5000")
#     print("="*70 + "\n")
    
#     app.run(debug=True, host='0.0.0.0', port=5000)

# //version_3--(working)
# from flask import Flask, request, jsonify, send_from_directory, make_response
# from flask_cors import CORS
# from datetime import datetime, timedelta
# import joblib
# import pandas as pd
# import numpy as np
# import requests
# import os
# import xgboost as xgb
# import json
# import csv
# from io import StringIO, BytesIO
# from location_data import get_countries, get_states, get_cities, get_popular_regions

# app = Flask(__name__)
# CORS(app)

# # Set random seed for reproducibility but allow variation
# np.random.seed(None)

# # Load trained model
# try:
#     model = joblib.load('models/monsoon_model_xgboost.pkl')
#     feature_names = joblib.load('models/feature_names_xgboost.pkl')
#     print("🚀 XGBoost Model loaded successfully!")
#     print(f"📊 Model expects {len(feature_names)} features")
# except Exception as e:
#     print(f"⚠ Model loading error: {e}")
#     print("💡 Please run train_model.py first")
#     model = None
#     feature_names = []

# class NASAPowerAPI:
#     """NASA POWER API for weather data"""
    
#     BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
#     PARAMETERS = [
#         'PRECTOTCORR',  # Precipitation
#         'T2M',          # Temperature
#         'RH2M',         # Humidity
#         'WS10M',        # Wind Speed
#         'PS',           # Pressure
#     ]
    
#     @classmethod
#     def fetch_clean_data(cls, latitude, longitude, days=180):
#         """Fetch historical data for predictions"""
#         end_date = datetime.now()
#         start_date = end_date - timedelta(days=days)
        
#         params = {
#             'parameters': ','.join(cls.PARAMETERS),
#             'community': 'ag',
#             'longitude': longitude,
#             'latitude': latitude,
#             'start': start_date.strftime('%Y%m%d'),
#             'end': end_date.strftime('%Y%m%d'),
#             'format': 'JSON'
#         }
        
#         try:
#             print(f"📡 Fetching {days} days of data...")
#             response = requests.get(cls.BASE_URL, params=params, timeout=30)
#             response.raise_for_status()
            
#             data = response.json()
            
#             if 'properties' not in data or 'parameter' not in data['properties']:
#                 return None
                
#             parameter_data = data['properties']['parameter']
            
#             if cls.PARAMETERS[0] not in parameter_data:
#                 return None
                
#             dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            
#             if not dates:
#                 return None
            
#             records = []
            
#             for date in dates:
#                 record = {'date': datetime.strptime(date, '%Y%m%d')}
                
#                 for param in cls.PARAMETERS:
#                     value = parameter_data[param].get(date, np.nan)
#                     if value in [-999, None, '']:
#                         value = np.nan
#                     record[param] = value
                
#                 records.append(record)
            
#             df = pd.DataFrame(records)
            
#             column_mapping = {
#                 'PRECTOTCORR': 'rainfall',
#                 'T2M': 'temperature',
#                 'RH2M': 'humidity',
#                 'WS10M': 'wind_speed',
#                 'PS': 'pressure',
#             }
            
#             df = df.rename(columns=column_mapping)
#             df = cls.clean_dataframe(df)
            
#             return df
            
#         except Exception as e:
#             print(f"❌ NASA POWER API error: {e}")
#             return None
    
#     @staticmethod
#     def clean_dataframe(df):
#         """Clean and fill missing values"""
#         df = df.copy()
        
#         for col in ['temperature', 'humidity', 'pressure', 'wind_speed']:
#             if col in df.columns:
#                 df[col] = df[col].interpolate(method='linear').ffill().bfill()
                
#                 if col == 'temperature':
#                     df[col] = df[col].fillna(27.0)
#                 elif col == 'humidity':
#                     df[col] = df[col].fillna(65.0)
#                 elif col == 'pressure':
#                     df[col] = df[col].fillna(101.3)
#                 elif col == 'wind_speed':
#                     df[col] = df[col].fillna(3.0)
        
#         if 'rainfall' in df.columns:
#             df['rainfall'] = df['rainfall'].fillna(0)
        
#         return df

# def create_prediction_features(df):
#     """Create features for prediction"""
#     df = df.copy()
#     df['date'] = pd.to_datetime(df['date'])
#     df = df.sort_values('date').reset_index(drop=True)
    
#     # Temporal features
#     df['month'] = df['date'].dt.month
#     df['day_of_year'] = df['date'].dt.dayofyear
#     df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
#     df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
#     # Monsoon progression
#     df['days_since_june1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-06-01')).dt.days
#     df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122
    
#     # Rolling statistics
#     windows = [3, 7, 14]
#     for window in windows:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
#         if 'temperature' in df.columns:
#             df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
#         if 'humidity' in df.columns:
#             df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
    
#     # Lag features
#     lags = [1, 2, 3, 7]
#     for lag in lags:
#         if 'rainfall' in df.columns:
#             df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
#         if 'temperature' in df.columns:
#             df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
#         if 'humidity' in df.columns:
#             df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
    
#     # Change features
#     if 'temperature' in df.columns:
#         df['temperature_change'] = df['temperature'].diff()
#     if 'pressure' in df.columns:
#         df['pressure_change'] = df['pressure'].diff()
#     if 'humidity' in df.columns:
#         df['humidity_change'] = df['humidity'].diff()
    
#     # Seasonal markers
#     df['is_pre_monsoon'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
#     df['is_monsoon_season'] = ((df['month'] >= 6) & (df['month'] <= 9)).astype(int)
#     df['is_post_monsoon'] = ((df['month'] >= 10) & (df['month'] <= 12)).astype(int)
    
#     # Weather interactions
#     df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
#     df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    
#     # Cumulative rainfall
#     df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
#     df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    
#     df = df.ffill().bfill().fillna(0)
#     df = df.replace([np.inf, -np.inf], 0)
    
#     return df

# def simulate_future_weather(df_historical, future_date):
#     """Simulate realistic future weather based on historical patterns"""
#     current_month = future_date.month
    
#     # Get historical data for same month from last 3 years
#     same_month_historical = df_historical[df_historical['date'].dt.month == current_month]
    
#     if len(same_month_historical) == 0:
#         # Fallback to overall averages
#         same_month_historical = df_historical.tail(30)
    
#     # Calculate statistics
#     stats = {
#         'temperature': {
#             'mean': same_month_historical['temperature'].mean(),
#             'std': same_month_historical['temperature'].std()
#         },
#         'humidity': {
#             'mean': same_month_historical['humidity'].mean(),
#             'std': same_month_historical['humidity'].std()
#         },
#         'pressure': {
#             'mean': same_month_historical['pressure'].mean(),
#             'std': same_month_historical['pressure'].std()
#         },
#         'wind_speed': {
#             'mean': same_month_historical['wind_speed'].mean(),
#             'std': same_month_historical['wind_speed'].std()
#         },
#         'rainfall': {
#             'mean': same_month_historical['rainfall'].mean(),
#             'std': same_month_historical['rainfall'].std()
#         }
#     }
    
#     # Generate realistic values with natural variation
#     simulated = {}
#     for param in ['temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']:
#         mean = stats[param]['mean']
#         std = stats[param]['std'] if stats[param]['std'] > 0 else mean * 0.1
        
#         # Add day-to-day variation
#         value = np.random.normal(mean, std * 0.5)
        
#         # Apply realistic constraints
#         if param == 'temperature':
#             value = max(0, min(50, value))
#         elif param == 'humidity':
#             value = max(10, min(100, value))
#         elif param == 'pressure':
#             value = max(90, min(110, value))
#         elif param == 'wind_speed':
#             value = max(0, min(20, value))
#         elif param == 'rainfall':
#             value = max(0, value)
        
#         simulated[param] = value
    
#     return simulated

# def predict_future_dates_ADVANCED(df_historical, target_date, model, feature_names):
#     """Advanced prediction with realistic weather simulation"""
    
#     print(f"\n🔮 ADVANCED PREDICTION ENGINE")
#     print(f"   Historical data: {len(df_historical)} days")
#     print(f"   Target date: {target_date.strftime('%Y-%m-%d')}")
    
#     # Prepare historical features
#     df_features = create_prediction_features(df_historical.copy())
    
#     predictions = []
#     current_date = df_historical['date'].max()
#     days_to_predict = (target_date - current_date).days
    
#     print(f"   Predicting {days_to_predict} days ahead...\n")
    
#     # Create evolving dataframe
#     evolving_df = df_features.copy()
    
#     for day_offset in range(1, days_to_predict + 1):
#         future_date = current_date + timedelta(days=day_offset)
        
#         # CRITICAL: Simulate realistic future weather
#         simulated_weather = simulate_future_weather(df_historical, future_date)
        
#         # Create new row with simulated weather
#         new_row = {
#             'date': future_date,
#             'temperature': simulated_weather['temperature'],
#             'humidity': simulated_weather['humidity'],
#             'pressure': simulated_weather['pressure'],
#             'wind_speed': simulated_weather['wind_speed'],
#             'rainfall': simulated_weather['rainfall']
#         }
        
#         # Add to evolving dataframe
#         new_df = pd.DataFrame([new_row])
#         evolving_df = pd.concat([evolving_df, new_df], ignore_index=True)
        
#         # Recalculate ALL features with new data
#         evolving_df = create_prediction_features(evolving_df)
        
#         # Get the latest row with all features
#         latest_row = evolving_df.iloc[-1]
        
#         # Make prediction
#         try:
#             X_pred = pd.DataFrame([latest_row[feature_names]])
            
#             # Get prediction probabilities
#             prob = model.predict_proba(X_pred)[0][1]
#             pred = model.predict(X_pred)[0]
            
#             predictions.append({
#                 'date': future_date,
#                 'probability': float(prob),
#                 'prediction': int(pred),
#                 'weather': simulated_weather
#             })
            
#             print(f"   Day {day_offset:2d} ({future_date.strftime('%b %d')}): "
#                   f"{prob*100:5.1f}% | "
#                   f"Temp:{simulated_weather['temperature']:.1f}°C | "
#                   f"Rain:{simulated_weather['rainfall']:.1f}mm | "
#                   f"Humid:{simulated_weather['humidity']:.1f}%")
            
#         except Exception as e:
#             print(f"   ⚠️  Error on day {day_offset}: {e}")
#             continue
    
#     print(f"\n✅ Generated {len(predictions)} predictions")
#     return predictions

# def generate_farming_advice(probability, month, location_name, forecast_date, days_ahead):
#     """Generate farming advice based on prediction"""
    
#     # Determine season
#     if month in [6, 7, 8, 9]:
#         season = "Southwest Monsoon Season"
#         season_context = f"🌧️ Peak monsoon period (June-September) - Forecast for {days_ahead} days ahead"
#     elif month in [3, 4, 5]:
#         season = "Pre-Monsoon Season"
#         season_context = f"☀️ Pre-monsoon period - Monsoon onset prediction for {days_ahead} days ahead"
#     elif month in [10, 11]:
#         season = "Post-Monsoon/Northeast Monsoon"
#         season_context = f"🍂 Post-monsoon period - Forecast for {days_ahead} days ahead"
#     else:
#         season = "Winter Season"
#         season_context = f"❄️ Winter period - Forecast for {days_ahead} days ahead"
    
#     if probability >= 0.7:
#         level = "HIGH"
#         message = f"Strong monsoon activity predicted for {location_name} on {forecast_date}!"
#         advice = "Heavy rainfall expected. Prepare drainage, protect crops from excess water."
#         crops = ["Rice", "Maize", "Cotton", "Sugarcane", "Groundnut", "Soybean"]
#         actions = [
#             "🌱 Perfect time for planting water-intensive crops",
#             "🚜 Ensure proper field drainage to prevent waterlogging",
#             "💧 Set up rainwater harvesting systems",
#             "🔧 Inspect irrigation equipment before monsoon arrives",
#             "📦 Protect stored seeds from moisture",
#             "🛡️ Apply preventive fungicides for crop protection"
#         ]
#         timeline = f"Prepare immediately - monsoon expected in {days_ahead} days"
#         risk_level = "Low drought risk, prepare for potential flooding"
        
#     elif probability >= 0.5:
#         level = "MEDIUM HIGH"
#         message = f"Moderate to high monsoon activity expected in {location_name} by {forecast_date}."
#         advice = "Good conditions predicted. Plan crop activities accordingly."
#         crops = ["Rice", "Cotton", "Maize", "Pulses", "Vegetables", "Millets"]
#         actions = [
#             "🌾 Good window for planting medium water-requirement crops",
#             "📊 Start soil preparation now",
#             "🌡️ Monitor weather updates daily",
#             "💧 Prepare irrigation as backup",
#             "🌿 Consider staggered planting",
#             "📅 Plan harvesting schedule for current crops"
#         ]
#         timeline = f"Start preparation now - activity expected in {days_ahead} days"
#         risk_level = "Moderate - balanced conditions predicted"
        
#     elif probability >= 0.3:
#         level = "MEDIUM"
#         message = f"Uncertain monsoon patterns predicted for {location_name} around {forecast_date}."
#         advice = "Exercise caution. Maintain irrigation readiness as backup."
#         crops = ["Millets", "Sorghum", "Groundnut", "Pulses", "Cotton"]
#         actions = [
#             "🏜️ Consider drought-resistant varieties as backup",
#             "💦 Ensure irrigation systems are operational",
#             "🌱 Use drip irrigation for efficiency",
#             "🛢️ Build water storage capacity",
#             "📈 Diversify crop portfolio",
#             "🔬 Test soil moisture regularly"
#         ]
#         timeline = f"Prepare for uncertainty over next {days_ahead} days"
#         risk_level = "Moderate to High - prepare for variable conditions"
        
#     else:
#         level = "LOW"
#         message = f"Low monsoon probability for {location_name} on {forecast_date}. Dry conditions likely."
#         advice = "Critical: Prioritize drought management strategies."
#         crops = ["Millets", "Sorghum", "Groundnut", "Chickpea", "Sesame"]
#         actions = [
#             "🌵 Plant only drought-resistant crops",
#             "💧 Implement water conservation measures NOW",
#             "🚰 Maximize drip irrigation efficiency",
#             "🌾 Reduce planted area to match water availability",
#             "📊 Monitor groundwater levels",
#             "🔄 Consider crop insurance",
#             "🌱 Apply mulching to retain soil moisture"
#         ]
#         timeline = f"Immediate action required - dry period ahead ({days_ahead} days)"
#         risk_level = "HIGH - Drought conditions very likely"
    
#     return {
#         "level": level,
#         "message": message,
#         "advice": advice,
#         "crops": crops,
#         "actions": actions,
#         "season": season,
#         "season_context": season_context,
#         "timeline": timeline,
#         "risk_level": risk_level
#     }

# # API Routes

# @app.route('/')
# def home():
#     return send_from_directory('.', 'index.html')

# @app.route('/api/health', methods=['GET'])
# def health_check():
#     return jsonify({
#         'status': 'online',
#         'model_loaded': model is not None,
#         'features': len(feature_names) if feature_names else 0,
#         'timestamp': datetime.now().isoformat()
#     })

# @app.route('/api/locations/countries', methods=['GET'])
# def get_countries_route():
#     try:
#         countries = get_countries()
#         return jsonify({'countries': countries})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/states/<country>', methods=['GET'])
# def get_states_route(country):
#     try:
#         states = get_states(country)
#         return jsonify({'states': states})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/cities/<country>/<state>', methods=['GET'])
# def get_cities_route(country, state):
#     try:
#         cities = get_cities(country, state)
#         return jsonify({'cities': cities})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/locations/popular', methods=['GET'])
# def get_popular_route():
#     try:
#         regions = get_popular_regions()
#         for region in regions:
#             region['country'] = 'India'
#         return jsonify({'regions': regions})
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/forecast', methods=['POST'])
# def get_forecast():
#     """Get monsoon forecast - ADVANCED VERSION"""
#     try:
#         data = request.json
#         latitude = float(data.get('latitude'))
#         longitude = float(data.get('longitude'))
#         location_name = data.get('location_name', 'Unknown Location')
#         forecast_days = int(data.get('forecast_days', 7))
        
#         print(f"\n{'='*70}")
#         print(f"🎯 FORECAST REQUEST")
#         print(f"   Location: {location_name} ({latitude}°N, {longitude}°E)")
#         print(f"   Days ahead: {forecast_days}")
#         print(f"{'='*70}")
        
#         if model is None or not feature_names:
#             return jsonify({
#                 'error': 'Model not loaded. Please train the model first.'
#             }), 503
        
#         # Fetch historical data
#         df = NASAPowerAPI.fetch_clean_data(latitude, longitude, days=180)
        
#         if df is None or len(df) < 60:
#             return jsonify({
#                 'error': 'Unable to fetch sufficient weather data'
#             }), 500
        
#         print(f"✅ Fetched {len(df)} days of historical data")
        
#         # Calculate target date
#         target_date = datetime.now() + timedelta(days=forecast_days)
        
#         # Use ADVANCED prediction
#         future_predictions = predict_future_dates_ADVANCED(df, target_date, model, feature_names)
        
#         if not future_predictions:
#             return jsonify({'error': 'Unable to generate forecast'}), 500
        
#         # Get target date prediction
#         target_prediction = future_predictions[-1]
#         probability = target_prediction['probability']
        
#         # Get current weather
#         latest_data = df.iloc[-1]
#         current_weather = {
#             'temperature': f"{latest_data['temperature']:.1f}°C",
#             'humidity': f"{latest_data['humidity']:.1f}%",
#             'rainfall': f"{latest_data['rainfall']:.1f}mm",
#             'wind_speed': f"{latest_data['wind_speed']:.1f}m/s",
#             'date': latest_data['date'].strftime('%Y-%m-%d')
#         }
        
#         # Confidence level
#         if probability >= 0.75 or probability <= 0.25:
#             confidence = "HIGH"
#         elif probability >= 0.60 or probability <= 0.40:
#             confidence = "MEDIUM"
#         else:
#             confidence = "LOW"
        
#         # Generate advice
#         advice = generate_farming_advice(
#             probability, 
#             target_date.month, 
#             location_name,
#             target_date.strftime('%B %d, %Y'),
#             forecast_days
#         )
        
#         # Create 7-day forecast summary
#         daily_forecast = []
#         step = max(1, len(future_predictions) // 7)
#         for i in range(0, len(future_predictions), step):
#             if len(daily_forecast) >= 7:
#                 break
#             pred = future_predictions[i]
#             daily_forecast.append({
#                 'date': pred['date'].strftime('%Y-%m-%d'),
#                 'day': pred['date'].strftime('%a'),
#                 'probability': round(pred['probability'] * 100, 1),
#                 'prediction': 'Rain Likely' if pred['prediction'] == 1 else 'Dry'
#             })
        
#         response = {
#             'success': True,
#             'location': {
#                 'name': location_name,
#                 'latitude': latitude,
#                 'longitude': longitude
#             },
#             'forecast': {
#                 'target_date': target_date.strftime('%Y-%m-%d'),
#                 'days_ahead': forecast_days,
#                 'monsoon_probability': float(probability),
#                 'prediction': 'Rain Likely' if target_prediction['prediction'] == 1 else 'Dry Conditions',
#                 'confidence': confidence,
#                 'forecast_generated': datetime.now().isoformat()
#             },
#             'daily_forecast': daily_forecast,
#             'current_weather': current_weather,
#             'advice': advice,
#             'data_quality': {
#                 'historical_records': len(df),
#                 'data_source': 'NASA POWER Satellite',
#                 'model': 'XGBoost AI',
#                 'last_data_date': df['date'].max().strftime('%Y-%m-%d')
#             },
#             # Add raw data for export
#             'export_data': {
#                 'historical_data': df.tail(30).to_dict('records'),
#                 'predictions': future_predictions
#             }
#         }
        
#         print(f"\n{'='*70}")
#         print(f"✅ FORECAST COMPLETE")
#         print(f"   Target probability: {probability*100:.1f}%")
#         print(f"   Confidence: {confidence}")
#         print(f"{'='*70}\n")
        
#         return jsonify(response)
        
#     except Exception as e:
#         print(f"\n❌ ERROR: {e}")
#         import traceback
#         traceback.print_exc()
#         return jsonify({'error': f'Error generating forecast: {str(e)}'}), 500

# # NEW: Export endpoints
# @app.route('/api/export/csv', methods=['POST'])
# def export_csv():
#     """Export forecast data as CSV"""
#     try:
#         data = request.json
        
#         # Create CSV
#         output = StringIO()
#         writer = csv.writer(output)
        
#         # Write header
#         writer.writerow(['Monsoon Forecast Report'])
#         writer.writerow(['Location', data['location']['name']])
#         writer.writerow(['Latitude', data['location']['latitude']])
#         writer.writerow(['Longitude', data['location']['longitude']])
#         writer.writerow(['Forecast Date', data['forecast']['target_date']])
#         writer.writerow(['Days Ahead', data['forecast']['days_ahead']])
#         writer.writerow(['Monsoon Probability', f"{data['forecast']['monsoon_probability']*100:.1f}%"])
#         writer.writerow(['Prediction', data['forecast']['prediction']])
#         writer.writerow(['Confidence', data['forecast']['confidence']])
#         writer.writerow([])
        
#         # Daily forecast
#         writer.writerow(['Daily Forecast'])
#         writer.writerow(['Date', 'Day', 'Probability (%)', 'Prediction'])
#         for day in data['daily_forecast']:
#             writer.writerow([day['date'], day['day'], day['probability'], day['prediction']])
        
#         writer.writerow([])
        
#         # Current weather
#         writer.writerow(['Current Weather'])
#         writer.writerow(['Temperature', data['current_weather']['temperature']])
#         writer.writerow(['Humidity', data['current_weather']['humidity']])
#         writer.writerow(['Rainfall', data['current_weather']['rainfall']])
#         writer.writerow(['Wind Speed', data['current_weather']['wind_speed']])
        
#         writer.writerow([])
        
#         # Recommendations
#         writer.writerow(['Farming Recommendations'])
#         writer.writerow(['Alert Level', data['advice']['level']])
#         writer.writerow(['Message', data['advice']['message']])
#         writer.writerow(['Advice', data['advice']['advice']])
#         writer.writerow(['Timeline', data['advice']['timeline']])
#         writer.writerow(['Risk Level', data['advice']['risk_level']])
        
#         writer.writerow([])
#         writer.writerow(['Recommended Crops'])
#         for crop in data['advice']['crops']:
#             writer.writerow([crop])
        
#         writer.writerow([])
#         writer.writerow(['Action Items'])
#         for action in data['advice']['actions']:
#             writer.writerow([action])
        
#         # Create response
#         response = make_response(output.getvalue())
#         response.headers['Content-Disposition'] = f'attachment; filename=monsoon_forecast_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
#         response.headers['Content-Type'] = 'text/csv'
        
#         return response
        
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/export/json', methods=['POST'])
# def export_json():
#     """Export forecast data as JSON"""
#     try:
#         data = request.json
        
#         # Create formatted JSON
#         export_data = {
#             'report_generated': datetime.now().isoformat(),
#             'location': data['location'],
#             'forecast': data['forecast'],
#             'daily_forecast': data['daily_forecast'],
#             'current_weather': data['current_weather'],
#             'recommendations': data['advice'],
#             'data_quality': data['data_quality']
#         }
        
#         # Create response
#         response = make_response(json.dumps(export_data, indent=2))
#         response.headers['Content-Disposition'] = f'attachment; filename=monsoon_forecast_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
#         response.headers['Content-Type'] = 'application/json'
        
#         return response
        
#     except Exception as e:
#         return jsonify({'error': str(e)}), 500

# if __name__ == '__main__':
#     print("\n" + "="*70)
#     print("🌧️  AI-DRIVEN MONSOON FORECASTING API")
#     print("     ADVANCED WEATHER SIMULATION ENGINE")
#     print("="*70)
#     print("🚀 Starting Flask server...")
#     print("📡 API: http://localhost:5000")
#     print("🌐 Dashboard: http://localhost:5000")
#     print("="*70 + "\n")
    
    # app.run(debug=True, host='0.0.0.0', port=5000)
    
# -----version4---

from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
from datetime import datetime, timedelta
import joblib
import pandas as pd
import numpy as np
import requests
import os
import xgboost as xgb
import json
import csv
from io import StringIO, BytesIO
from twilio.rest import Client
from location_data import get_countries, get_states, get_cities, get_popular_regions

app = Flask(__name__)
CORS(app)

# Set random seed for reproducibility but allow variation
np.random.seed(None)

model = None
feature_names = []
ensemble_models = {}
model_note_text = None
try:
    if os.path.exists('models/canada_rain_model_xgboost.pkl') and os.path.exists('models/canada_rain_model_randomforest.pkl') and os.path.exists('models/canada_feature_names_xgboost.pkl'):
        xgb_model = joblib.load('models/canada_rain_model_xgboost.pkl')
        rf_model = joblib.load('models/canada_rain_model_randomforest.pkl')
        feature_names = joblib.load('models/canada_feature_names_xgboost.pkl')
        ensemble_models['xgb'] = xgb_model
        ensemble_models['rf'] = rf_model
        model = xgb_model  # default single model reference
        print("🚀 Canada XGBoost + RandomForest Ensemble loaded successfully!")
        print(f"📊 Canada models expect {len(feature_names)} features")
        model_note_text = 'Model trained on Canada data (proof-of-concept). Using XGBoost + RandomForest ensemble.'
    elif os.path.exists('models/canada_rain_model_xgboost.pkl') and os.path.exists('models/canada_feature_names_xgboost.pkl'):
        model = joblib.load('models/canada_rain_model_xgboost.pkl')
        feature_names = joblib.load('models/canada_feature_names_xgboost.pkl')
        print("🚀 Canada XGBoost Model loaded successfully!")
        print(f"📊 Canada model expects {len(feature_names)} features")
        model_note_text = 'Model trained on Canada data (proof-of-concept). Consider expanding training data for production.'
    else:
        # Fallback to previous monsoon model
        model = joblib.load('models/monsoon_model_xgboost.pkl')
        feature_names = joblib.load('models/feature_names_xgboost.pkl')
        print("🚀 XGBoost Model loaded successfully (fallback)!")
        print(f"📊 Model expects {len(feature_names)} features")
        model_note_text = 'Model was originally trained for Indian monsoon patterns — consider retraining with Canadian data for optimal results'
except Exception as e:
    print(f"⚠ Model loading error: {e}")
    print("💡 Please run train_model.py first")
    model = None
    feature_names = []
    ensemble_models = {}

class NASAPowerAPI:
    """NASA POWER API for weather data"""
    
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
    
    PARAMETERS = [
        'PRECTOTCORR',  # Precipitation
        'T2M',          # Temperature
        'RH2M',         # Humidity
        'WS10M',        # Wind Speed
        'PS',           # Pressure
    ]
    
    @classmethod
    def fetch_clean_data(cls, latitude, longitude, days=180):
        """Fetch historical data for predictions"""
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
            print(f"📡 Fetching {days} days of data...")
            response = requests.get(cls.BASE_URL, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if 'properties' not in data or 'parameter' not in data['properties']:
                return None
                
            parameter_data = data['properties']['parameter']
            
            if cls.PARAMETERS[0] not in parameter_data:
                return None
                
            dates = list(parameter_data[cls.PARAMETERS[0]].keys())
            
            if not dates:
                return None
            
            records = []
            
            for date in dates:
                record = {'date': datetime.strptime(date, '%Y%m%d')}
                
                for param in cls.PARAMETERS:
                    value = parameter_data[param].get(date, np.nan)
                    if value in [-999, None, '']:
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
            df = cls.clean_dataframe(df)
            
            return df
            
        except Exception as e:
            print(f"❌ NASA POWER API error: {e}")
            return None
    
    @staticmethod
    def clean_dataframe(df):
        """Clean and fill missing values"""
        df = df.copy()
        
        for col in ['temperature', 'humidity', 'pressure', 'wind_speed']:
            if col in df.columns:
                df[col] = df[col].interpolate(method='linear').ffill().bfill()
                
                if col == 'temperature':
                    df[col] = df[col].fillna(27.0)
                elif col == 'humidity':
                    df[col] = df[col].fillna(65.0)
                elif col == 'pressure':
                    df[col] = df[col].fillna(101.3)
                elif col == 'wind_speed':
                    df[col] = df[col].fillna(3.0)
        
        if 'rainfall' in df.columns:
            df['rainfall'] = df['rainfall'].fillna(0)
        
        return df

def create_prediction_features(df):
    """Create features for prediction"""
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    
    # Temporal features
    df['month'] = df['date'].dt.month
    df['day_of_year'] = df['date'].dt.dayofyear
    df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
    # Monsoon progression
    df['days_since_june1'] = (df['date'] - pd.to_datetime(df['date'].dt.year.astype(str) + '-06-01')).dt.days
    df['monsoon_progress'] = df['days_since_june1'].clip(lower=0, upper=122) / 122
    
    # Rolling statistics
    windows = [3, 7, 14]
    for window in windows:
        if 'rainfall' in df.columns:
            df[f'rainfall_ma{window}'] = df['rainfall'].rolling(window, min_periods=1).mean()
        if 'temperature' in df.columns:
            df[f'temperature_ma{window}'] = df['temperature'].rolling(window, min_periods=1).mean()
        if 'humidity' in df.columns:
            df[f'humidity_ma{window}'] = df['humidity'].rolling(window, min_periods=1).mean()
    
    # Lag features
    lags = [1, 2, 3, 7]
    for lag in lags:
        if 'rainfall' in df.columns:
            df[f'rainfall_lag{lag}'] = df['rainfall'].shift(lag)
        if 'temperature' in df.columns:
            df[f'temperature_lag{lag}'] = df['temperature'].shift(lag)
        if 'humidity' in df.columns:
            df[f'humidity_lag{lag}'] = df['humidity'].shift(lag)
    
    # Change features
    if 'temperature' in df.columns:
        df['temperature_change'] = df['temperature'].diff()
    if 'pressure' in df.columns:
        df['pressure_change'] = df['pressure'].diff()
    if 'humidity' in df.columns:
        df['humidity_change'] = df['humidity'].diff()
    
    # Seasonal markers
    # Canadian seasonal markers (winter/spring/summer/fall)
    df['is_winter'] = ((df['month'] == 12) | (df['month'] <= 2)).astype(int)
    df['is_spring'] = ((df['month'] >= 3) & (df['month'] <= 5)).astype(int)
    df['is_summer'] = ((df['month'] >= 6) & (df['month'] <= 8)).astype(int)
    df['is_fall'] = ((df['month'] >= 9) & (df['month'] <= 11)).astype(int)

    # Keep legacy monsoon flags (for compatibility) but set to zero for non-Indian locations
    df['is_pre_monsoon'] = 0
    df['is_monsoon_season'] = 0
    df['is_post_monsoon'] = 0
    
    # Weather interactions
    df['temp_humidity_index'] = df['temperature'] * (df['humidity'] / 100)
    df['rain_wind_interaction'] = df['rainfall'] * df['wind_speed']
    
    # Cumulative rainfall
    df['cumulative_rainfall_7d'] = df['rainfall'].rolling(7, min_periods=1).sum()
    df['cumulative_rainfall_30d'] = df['rainfall'].rolling(30, min_periods=1).sum()
    
    df = df.ffill().bfill().fillna(0)
    df = df.replace([np.inf, -np.inf], 0)
    
    return df

def simulate_future_weather(df_historical, future_date):
    """Simulate realistic future weather based on historical patterns"""
    current_month = future_date.month
    
    # Get historical data for same month from last 3 years
    same_month_historical = df_historical[df_historical['date'].dt.month == current_month]
    
    if len(same_month_historical) == 0:
        # Fallback to overall averages
        same_month_historical = df_historical.tail(30)
    
    # Calculate statistics
    stats = {
        'temperature': {
            'mean': same_month_historical['temperature'].mean(),
            'std': same_month_historical['temperature'].std()
        },
        'humidity': {
            'mean': same_month_historical['humidity'].mean(),
            'std': same_month_historical['humidity'].std()
        },
        'pressure': {
            'mean': same_month_historical['pressure'].mean(),
            'std': same_month_historical['pressure'].std()
        },
        'wind_speed': {
            'mean': same_month_historical['wind_speed'].mean(),
            'std': same_month_historical['wind_speed'].std()
        },
        'rainfall': {
            'mean': same_month_historical['rainfall'].mean(),
            'std': same_month_historical['rainfall'].std()
        }
    }
    
    # Generate realistic values with natural variation
    simulated = {}
    for param in ['temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']:
        mean = stats[param]['mean']
        std = stats[param]['std'] if stats[param]['std'] > 0 else mean * 0.1
        
        # Add day-to-day variation
        value = np.random.normal(mean, std * 0.5)
        
        # Apply realistic constraints
        if param == 'temperature':
            value = max(0, min(50, value))
        elif param == 'humidity':
            value = max(10, min(100, value))
        elif param == 'pressure':
            value = max(90, min(110, value))
        elif param == 'wind_speed':
            value = max(0, min(20, value))
        elif param == 'rainfall':
            value = max(0, value)
        
        simulated[param] = value
    
    return simulated

def predict_future_dates_ADVANCED(df_historical, target_date, model, feature_names):
    """Advanced prediction with realistic weather simulation"""
    
    print(f"\n🔮 ADVANCED PREDICTION ENGINE")
    print(f"   Historical data: {len(df_historical)} days")
    print(f"   Target date: {target_date.strftime('%Y-%m-%d')}")
    
    # Prepare historical features
    df_features = create_prediction_features(df_historical.copy())
    
    predictions = []
    current_date = df_historical['date'].max()
    days_to_predict = (target_date - current_date).days
    
    print(f"   Predicting {days_to_predict} days ahead...\n")
    
    # Create evolving dataframe
    evolving_df = df_features.copy()
    
    for day_offset in range(1, days_to_predict + 1):
        future_date = current_date + timedelta(days=day_offset)
        
        # CRITICAL: Simulate realistic future weather
        simulated_weather = simulate_future_weather(df_historical, future_date)
        
        # Create new row with simulated weather
        new_row = {
            'date': future_date,
            'temperature': simulated_weather['temperature'],
            'humidity': simulated_weather['humidity'],
            'pressure': simulated_weather['pressure'],
            'wind_speed': simulated_weather['wind_speed'],
            'rainfall': simulated_weather['rainfall']
        }
        
        # Add to evolving dataframe
        new_df = pd.DataFrame([new_row])
        evolving_df = pd.concat([evolving_df, new_df], ignore_index=True)
        
        # Recalculate ALL features with new data
        evolving_df = create_prediction_features(evolving_df)
        
        # Get the latest row with all features
        latest_row = evolving_df.iloc[-1]
        
        # Make prediction
        try:
            X_pred = pd.DataFrame([latest_row[feature_names]])
            
            # Get prediction probabilities
            prob = model.predict_proba(X_pred)[0][1]
            pred = model.predict(X_pred)[0]
            
            predictions.append({
                'date': future_date,
                'probability': float(prob),
                'prediction': int(pred),
                'weather': simulated_weather
            })
            
            print(f"   Day {day_offset:2d} ({future_date.strftime('%b %d')}): "
                  f"{prob*100:5.1f}% | "
                  f"Temp:{simulated_weather['temperature']:.1f}°C | "
                  f"Rain:{simulated_weather['rainfall']:.1f}mm | "
                  f"Humid:{simulated_weather['humidity']:.1f}%")
            
        except Exception as e:
            print(f"   ⚠️  Error on day {day_offset}: {e}")
            continue
    
    print(f"\n✅ Generated {len(predictions)} predictions")
    return predictions

def generate_farming_advice(probability, month, location_name, forecast_date, days_ahead):
    """
    Generate farming advice for Canadian agricultural conditions.
    Recommended crops vary by season AND rainfall probability for realistic conditions.
    """

    # 🌦️ Canada's seasonal classification
    if month in [5, 6]:
        season = "Late Spring – Pre-Growing Season"
        season_context = f"🌱 Soil warming period – Forecast for the next {days_ahead} days"
    elif month in [7, 8]:
        season = "Peak Summer – Main Growing Season"
        season_context = f"☀️ Prime crop growth period – Forecast for {days_ahead} days ahead"
    elif month in [9]:
        season = "Late Summer – Early Harvest Season"
        season_context = f"🌾 Harvest preparation season – Forecast for {days_ahead} days ahead"
    elif month in [10]:
        season = "Fall – Harvest & Frost-Risk Season"
        season_context = f"🍂 High frost-risk period – Forecast for {days_ahead} days ahead"
    elif month in [11,12,1,2,3]:
        season = "Winter – Dormant/Planning Season"
        season_context = f"❄️ Winter weather outlook for {days_ahead} days ahead"
    else:
        season = "Early Spring – Soil Thawing Season"
        season_context = f"🌤️ Transition into planting season – Forecast for {days_ahead} days ahead"

    # Crop selection based on BOTH season AND probability
    # Late Spring (May-June) - Planting Season
    if month in [5, 6]:
        if probability >= 0.7:
            crops = ["Canola", "Spring Wheat", "Barley", "Field Peas", "Lentils"]
        elif probability >= 0.5:
            crops = ["Spring Wheat", "Canola", "Oats", "Pulses", "Flax"]
        elif probability >= 0.3:
            crops = ["Barley", "Oats", "Canola", "Field Peas", "Canaryseed"]
        else:
            crops = ["Spring Wheat", "Durum Wheat", "Mustard", "Safflower", "Buckwheat"]
    
    # Summer (July-August) - Growing Season
    elif month in [7, 8]:
        if probability >= 0.7:
            crops = ["Corn", "Soybeans", "Potatoes", "Sugar Beets", "Sunflower"]
        elif probability >= 0.5:
            crops = ["Corn", "Soybeans", "Sunflower", "Canola", "Potatoes"]
        elif probability >= 0.3:
            crops = ["Soybeans", "Sunflower", "Field Peas", "Beans", "Corn"]
        else:
            crops = ["Sunflower", "Mustard", "Chickpea", "Lentils", "Canola"]
    
    # Early Fall (September) - Harvest Prep
    elif month in [9]:
        if probability >= 0.7:
            crops = ["Winter Wheat", "Rye", "Winter Barley", "Winter Peas", "Fall Brassicas"]
        elif probability >= 0.5:
            crops = ["Winter Wheat", "Winter Barley", "Winter Rye", "Hairy Vetch", "Clover"]
        elif probability >= 0.3:
            crops = ["Winter Wheat", "Rye", "Winter Oats", "Winter Lentils", "Crimson Clover"]
        else:
            crops = ["Winter Wheat", "Durum Wheat", "Winter Rye", "Triticale", "Forage Radish"]
    
    # Fall Harvest (October) - Frost Risk
    elif month in [10]:
        if probability >= 0.7:
            crops = ["Winter Wheat", "Winter Rye", "Winter Barley", "Cover Crops", "Winter Peas"]
        elif probability >= 0.5:
            crops = ["Winter Wheat", "Winter Rye", "Winter Barley", "Alfalfa", "Red Clover"]
        elif probability >= 0.3:
            crops = ["Winter Wheat", "Winter Rye", "Hairy Vetch", "Clover", "Alfalfa"]
        else:
            crops = ["Winter Wheat", "Winter Rye", "Forage Radish", "Cover Crops", "Winter Vetch"]
    
    # Winter (Nov-Mar) - Dormant Season - Only stored/established crops
    elif month in [11, 12, 1, 2, 3]:
        if probability >= 0.7:
            crops = ["Winter Wheat (established)", "Winter Rye", "Perennial Alfalfa", "Winter Barley", "Stored Harvest"]
        elif probability >= 0.5:
            crops = ["Winter Wheat", "Winter Rye", "Alfalfa", "Winter Peas", "Perennial Pasture"]
        elif probability >= 0.3:
            crops = ["Winter Wheat", "Rye", "Winter Barley", "Established Alfalfa", "Winter Oats"]
        else:
            crops = ["Winter Wheat (cold hardy)", "Rye", "Winter Barley", "Cold-hardy Pasture", "Hairy Vetch"]
    
    # Early Spring (April) - Soil Thaw
    else:
        if probability >= 0.7:
            crops = ["Spring Peas", "Spring Barley", "Spring Wheat", "Forage Oats", "Radish"]
        elif probability >= 0.5:
            crops = ["Spring Wheat", "Spring Barley", "Spring Peas", "Oats", "Early Vegetables"]
        elif probability >= 0.3:
            crops = ["Spring Barley", "Oats", "Spring Wheat", "Spring Pulses", "Early Greens"]
        else:
            crops = ["Spring Wheat", "Oats", "Durum Wheat", "Spring Peas", "Canola"]

    # 🌧️ Probability-based actions and alert levels
    if probability >= 0.7:
        level = "HIGH"
        message = f"High likelihood of significant rainfall expected near {location_name} on {forecast_date}."
        advice = "Expect wet conditions. Protect fields from excessive moisture."
        actions = [
            "🚜 Delay seeding or field spray operations until soil drains",
            "🌧️ Check low-lying fields for flooding risk",
            "🛡️ Consider fungicide protection for cereal & soybean crops",
            "🚰 Ensure field drainage systems are clear",
            "📦 Protect stored grain from moisture exposure",
        ]
        timeline = f"Prepare immediately – rainfall expected in {days_ahead} days"
        risk_level = "Low drought risk, moderate to high flood potential"

    elif probability >= 0.5:
        level = "MEDIUM HIGH"
        message = f"Moderate rainfall likely for {location_name} around {forecast_date}."
        advice = "Good moisture conditions for crop development."
        actions = [
            "🌾 Ideal timing for nitrogen application if soil is workable",
            "☀️ Monitor temperatures for heat stress",
            "🧪 Check soil nutrient levels to prepare for growth surge",
            "🌿 Consider staged planting depending on soil moisture",
        ]
        timeline = f"Start planning – rainfall expected in {days_ahead} days"
        risk_level = "Balanced conditions"

    elif probability >= 0.3:
        level = "MEDIUM"
        message = f"Uncertain rainfall patterns near {location_name} on {forecast_date}."
        advice = "Prepare for mixed wet/dry conditions."
        actions = [
            "💦 Keep irrigation ready (especially for vegetables)",
            "🌡️ Monitor for early heat-stress during July–August",
            "🌱 Consider drought-tolerant varieties if planting soon",
            "🪵 Maintain soil moisture using mulching for small farms",
        ]
        timeline = f"Monitor weather closely over the next {days_ahead} days"
        risk_level = "Moderate variability"

    else:
        level = "LOW"
        message = f"Low rainfall probability for {location_name} on {forecast_date}. Dry conditions expected."
        advice = "Prioritize drought-management strategies."
        actions = [
            "🌾 Plant drought-tolerant crops or varieties",
            "💧 Reduce irrigation frequency but use targeted deep irrigation",
            "🌿 Avoid applying fertilizer before expected dry spell",
            "🛢️ Conserve stored water for critical growth stages",
            "☀️ Implement soil-moisture retention practices (mulching)",
        ]
        timeline = f"Act immediately – dry spell likely for {days_ahead} days"
        risk_level = "High drought risk"

    return {
        "level": level,
        "message": message,
        "advice": advice,
        "crops": crops,
        "actions": actions,
        "season": season,
        "season_context": season_context,
        "timeline": timeline,
        "risk_level": risk_level
    }

# API Routes

@app.route('/')
def home():
    return send_from_directory('.', 'index.html')
@app.route('/mobile_app.html')
def mobile_app():
    return send_from_directory('.', 'mobile_app.html')
@app.route('/app-icon.png')
def app_icon():
    return send_from_directory('.', 'app-icon.png')

@app.route('/api/subscribe-sms', methods=['POST'])
def subscribe_sms():
    phone = request.json.get('phone')
    location = request.json.get('location')
    
    # Store subscription in database
    # Send daily SMS with forecast
    
    return jsonify({'success': True})

@app.route('/favicon.ico')
def favicon():
    return send_from_directory('.', 'app-icon.png')
@app.route('/manifest.json')
def manifest():
    return send_from_directory('.', 'manifest.json')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'online',
        'model_loaded': model is not None,
        'features': len(feature_names) if feature_names else 0,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/locations/countries', methods=['GET'], endpoint='get_countries_route_v2')
def get_countries_route():
    try:
        countries = get_countries()
        return jsonify({'countries': countries})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/locations/states/<country>', methods=['GET'], endpoint='get_states_route_v2')
def get_states_route(country):
    try:
        states = get_states(country)
        return jsonify({'states': states})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/locations/cities/<country>/<state>', methods=['GET'], endpoint='get_cities_route_v2')
def get_cities_route(country, state):
    try:
        cities = get_cities(country, state)
        return jsonify({'cities': cities})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/locations/popular', methods=['GET'])
def get_popular_route():
    """Return popular agricultural regions (Canada-focused)."""
    try:
        regions = get_popular_regions()
        # Ensure country field for consistency
        for region in regions:
            region['country'] = 'Canada'
        return jsonify({'regions': regions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/locations/countries', methods=['GET'])
def get_countries_route():
    """Return list of available countries."""
    try:
        countries = get_countries()
        return jsonify({'countries': countries})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/locations/states/<country>', methods=['GET'])
def get_states_route(country):
    """Return list of states/provinces for a country."""
    try:
        states = get_states(country)
        return jsonify({'states': states})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/locations/cities/<country>/<state>', methods=['GET'])
def get_cities_route(country, state):
    """Return list of cities for a state/province."""
    try:
        cities = get_cities(country, state)
        return jsonify({'cities': cities})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/forecast', methods=['POST'])
def get_forecast():
    """Get monsoon forecast - ADVANCED VERSION"""
    try:
        data = request.json
        latitude = float(data.get('latitude'))
        longitude = float(data.get('longitude'))
        location_name = data.get('location_name', 'Unknown Location')
        forecast_days = int(data.get('forecast_days', 7))
        
        print(f"\n{'='*70}")
        print(f"🎯 FORECAST REQUEST")
        print(f"   Location: {location_name} ({latitude}°N, {longitude}°E)")
        print(f"   Days ahead: {forecast_days}")
        print(f"{'='*70}")
        
        if model is None or not feature_names:
            return jsonify({
                'error': 'Model not loaded. Please train the model first.'
            }), 503
        
        # Fetch historical data
        df = NASAPowerAPI.fetch_clean_data(latitude, longitude, days=180)
        
        if df is None or len(df) < 60:
            return jsonify({
                'error': 'Unable to fetch sufficient weather data'
            }), 500
        
        print(f"✅ Fetched {len(df)} days of historical data")
        
        # Calculate target date
        target_date = datetime.now() + timedelta(days=forecast_days)
        
        # Generate future-day predictions by simulating realistic next-day weather
        # and iteratively re-computing features so the model can predict.
        future_predictions = []
        try:
            df_features = create_prediction_features(df.copy())
            evolving_df = df_features.copy()
            current_date = df['date'].max()

            for day_offset in range(1, forecast_days + 1):
                future_date = current_date + timedelta(days=day_offset)

                # Simple simulation: use recent rolling means with light noise
                last_window = evolving_df.tail(7)
                sim = {}
                for col in ['temperature', 'humidity', 'pressure', 'wind_speed', 'rainfall']:
                    if col in last_window.columns and len(last_window) > 0:
                        meanv = float(last_window[col].mean())
                        # small relative noise
                        noise = np.random.normal(0, max(0.1, abs(meanv) * 0.05))
                        sim[col] = max(0.0, meanv + noise)
                    else:
                        sim[col] = 0.0

                new_row = {
                    'date': future_date,
                    'temperature': sim['temperature'],
                    'humidity': sim['humidity'],
                    'pressure': sim['pressure'],
                    'wind_speed': sim['wind_speed'],
                    'rainfall': sim['rainfall']
                }

                evolving_df = pd.concat([evolving_df, pd.DataFrame([new_row])], ignore_index=True)
                # Recompute features for the extended dataframe
                evolving_df = create_prediction_features(evolving_df)

                latest_row = evolving_df.iloc[-1]

                # Prepare feature vector for the model and ensure all expected features exist
                X_pred = pd.DataFrame([latest_row]).copy()
                missing_features = set(feature_names) - set(X_pred.columns)
                for mf in missing_features:
                    X_pred[mf] = 0
                X_pred = X_pred.reindex(columns=feature_names, fill_value=0)

                # Make prediction (robust to models without predict_proba)
                try:
                    def _get_prob(mdl, X):
                        try:
                            if hasattr(mdl, 'predict_proba'):
                                return float(mdl.predict_proba(X)[0][1])
                            elif hasattr(mdl, 'decision_function'):
                                sc = float(mdl.decision_function(X)[0])
                                return 1.0 / (1.0 + np.exp(-sc))
                            else:
                                p = int(mdl.predict(X)[0])
                                return float(p)
                        except Exception as ex:
                            print(f"   ⚠️ Model probability error: {ex}")
                            return 0.0

                    # If ensemble models are available, average their probabilities
                    if ensemble_models and 'xgb' in ensemble_models and 'rf' in ensemble_models:
                        prob_xgb = _get_prob(ensemble_models['xgb'], X_pred)
                        prob_rf = _get_prob(ensemble_models['rf'], X_pred)
                        prob = float((prob_xgb + prob_rf) / 2.0)
                    else:
                        prob = _get_prob(model, X_pred)

                    pred_label = int(prob >= 0.5)
                except Exception as e:
                    print(f"⚠ Prediction error on {future_date}: {e}")
                    prob = 0.0
                    pred_label = 0

                future_predictions.append({
                    'date': future_date,
                    'probability': prob,
                    'prediction': pred_label,
                    'weather': sim
                })

        except Exception as e:
            print(f"❌ Error generating future predictions: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({'error': f'Error generating forecast: {str(e)}'}), 500

        if not future_predictions:
            return jsonify({'error': 'Unable to generate forecast'}), 500

        # Get target date prediction
        target_prediction = future_predictions[-1]
        probability = target_prediction['probability']
        
        # Get current weather
        latest_data = df.iloc[-1]
        current_weather = {
            'temperature': f"{latest_data['temperature']:.1f}°C",
            'humidity': f"{latest_data['humidity']:.1f}%",
            'rainfall': f"{latest_data['rainfall']:.1f}mm",
            'wind_speed': f"{latest_data['wind_speed']:.1f}m/s",
            'date': latest_data['date'].strftime('%Y-%m-%d')
        }
        
        # Confidence level
        if probability >= 0.75 or probability <= 0.25:
            confidence = "HIGH"
        elif probability >= 0.60 or probability <= 0.40:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"
        
        # Generate advice
        advice = generate_farming_advice(
            probability, 
            target_date.month, 
            location_name,
            target_date.strftime('%B %d, %Y'),
            forecast_days
        )
        
        # Create 7-day forecast summary
        daily_forecast = []
        step = max(1, len(future_predictions) // 7)
        for i in range(0, len(future_predictions), step):
            if len(daily_forecast) >= 7:
                break
            pred = future_predictions[i]
            daily_forecast.append({
                'date': pred['date'].strftime('%Y-%m-%d'),
                'day': pred['date'].strftime('%a'),
                'probability': round(pred['probability'] * 100, 1),
                'prediction': 'Rain Likely' if pred['prediction'] == 1 else 'Dry'
            })
        
        response = {
            'success': True,
            'location': {
                'name': location_name,
                'latitude': latitude,
                'longitude': longitude
            },
            'forecast': {
                'target_date': target_date.strftime('%Y-%m-%d'),
                'days_ahead': forecast_days,
                'monsoon_probability': float(probability),
                'rain_probability': float(probability),
                'prediction': 'Rain Likely' if target_prediction['prediction'] == 1 else 'Dry Conditions',
                'confidence': confidence,
                'forecast_generated': datetime.now().isoformat()
            },
            'daily_forecast': daily_forecast,
            'current_weather': current_weather,
            'advice': advice,
            'data_quality': {
                'historical_records': len(df),
                'data_source': 'NASA POWER Satellite',
                'model': 'XGBoost AI',
                'last_data_date': df['date'].max().strftime('%Y-%m-%d')
            },
            # include model note when available
            'model_note': model_note_text if 'model_note_text' in globals() or 'model_note_text' in locals() else None,
            # Add raw data for export
            'export_data': {
                'historical_data': df.tail(30).to_dict('records'),
                'predictions': future_predictions
            }
        }
        
        print(f"\n{'='*70}")
        print(f"✅ FORECAST COMPLETE")
        print(f"   Target probability: {probability*100:.1f}%")
        print(f"   Confidence: {confidence}")
        print(f"{'='*70}\n")
        
        return jsonify(response)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error generating forecast: {str(e)}'}), 500

# NEW: Export endpoints
@app.route('/api/export/csv', methods=['POST'])
def export_csv():
    """Export COMPLETE forecast data as CSV including ALL NASA data"""
    try:
        data = request.json
        
        # Create CSV
        output = StringIO()
        writer = csv.writer(output)
        
        # SECTION 1: Report Header
        writer.writerow(['=' * 100])
        writer.writerow(['CANADA RAINFALL FORECAST REPORT - COMPLETE DATA EXPORT'])
        writer.writerow(['=' * 100])
        writer.writerow([])
        
        # SECTION 2: Location Information
        writer.writerow(['LOCATION DETAILS'])
        writer.writerow(['Location Name', data['location']['name']])
        writer.writerow(['Latitude', data['location']['latitude']])
        writer.writerow(['Longitude', data['location']['longitude']])
        writer.writerow(['Report Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        
        # SECTION 3: Forecast Summary
        writer.writerow(['FORECAST SUMMARY'])
        writer.writerow(['Target Date', data['forecast']['target_date']])
        writer.writerow(['Days Ahead', data['forecast']['days_ahead']])
        writer.writerow(['Monsoon Probability', f"{data['forecast']['monsoon_probability']*100:.1f}%"])
        writer.writerow(['Prediction', data['forecast']['prediction']])
        writer.writerow(['Confidence Level', data['forecast']['confidence']])
        writer.writerow(['Season', data['advice']['season']])
        writer.writerow([])
        
        # SECTION 4: Daily Forecast
        writer.writerow(['DAILY FORECAST (7-DAY)'])
        writer.writerow(['Date', 'Day', 'Probability (%)', 'Prediction Status'])
        for day in data['daily_forecast']:
            writer.writerow([day['date'], day['day'], day['probability'], day['prediction']])
        writer.writerow([])
        
        # SECTION 5: Current Weather Conditions
        writer.writerow(['CURRENT WEATHER CONDITIONS'])
        writer.writerow(['Parameter', 'Value'])
        writer.writerow(['Temperature', data['current_weather']['temperature']])
        writer.writerow(['Humidity', data['current_weather']['humidity']])
        writer.writerow(['Rainfall', data['current_weather']['rainfall']])
        writer.writerow(['Wind Speed', data['current_weather']['wind_speed']])
        writer.writerow(['Data Date', data['current_weather']['date']])
        writer.writerow([])
        
        # SECTION 6: NASA POWER Historical Data (Last 30 Days)
        if 'export_data' in data and 'historical_data' in data['export_data']:
            writer.writerow(['HISTORICAL WEATHER DATA (NASA POWER API - LAST 30 DAYS)'])
            writer.writerow(['Date', 'Temperature (°C)', 'Humidity (%)', 'Rainfall (mm)', 'Wind Speed (m/s)', 'Pressure (kPa)'])
            
            for record in data['export_data']['historical_data']:
                date_str = record['date'] if isinstance(record['date'], str) else str(record['date'])
                writer.writerow([
                    date_str,
                    f"{record.get('temperature', 0):.2f}",
                    f"{record.get('humidity', 0):.2f}",
                    f"{record.get('rainfall', 0):.2f}",
                    f"{record.get('wind_speed', 0):.2f}",
                    f"{record.get('pressure', 0):.2f}"
                ])
            writer.writerow([])
        
        # SECTION 7: Future Predictions (Detailed)
        if 'export_data' in data and 'predictions' in data['export_data']:
            writer.writerow(['FUTURE PREDICTIONS (AI-GENERATED FORECAST)'])
            writer.writerow(['Date', 'Day', 'Probability (%)', 'Prediction', 'Temperature (°C)', 'Humidity (%)', 'Rainfall (mm)', 'Wind Speed (m/s)', 'Pressure (kPa)'])
            
            for pred in data['export_data']['predictions']:
                date_obj = pred['date'] if isinstance(pred['date'], str) else str(pred['date'])
                weather = pred.get('weather', {})
                writer.writerow([
                    date_obj,
                    datetime.strptime(date_obj.split()[0], '%Y-%m-%d').strftime('%A') if isinstance(date_obj, str) else '',
                    f"{pred.get('probability', 0) * 100:.1f}",
                    'Rain Likely' if pred.get('prediction', 0) == 1 else 'Dry',
                    f"{weather.get('temperature', 0):.2f}",
                    f"{weather.get('humidity', 0):.2f}",
                    f"{weather.get('rainfall', 0):.2f}",
                    f"{weather.get('wind_speed', 0):.2f}",
                    f"{weather.get('pressure', 0):.2f}"
                ])
            writer.writerow([])
        
        # SECTION 8: Farming Recommendations
        writer.writerow(['FARMING RECOMMENDATIONS'])
        writer.writerow(['Alert Level', data['advice']['level']])
        writer.writerow(['Message', data['advice']['message']])
        writer.writerow(['Recommendation', data['advice']['advice']])
        writer.writerow(['Timeline', data['advice']['timeline']])
        writer.writerow(['Risk Level', data['advice']['risk_level']])
        writer.writerow([])
        
        # SECTION 9: Recommended Crops
        writer.writerow(['RECOMMENDED CROPS'])
        writer.writerow(['Crop Name'])
        for crop in data['advice']['crops']:
            writer.writerow([crop])
        writer.writerow([])
        
        # SECTION 10: Action Items
        writer.writerow(['FARMING ACTION ITEMS'])
        writer.writerow(['Action'])
        for action in data['advice']['actions']:
            writer.writerow([action])
        writer.writerow([])
        
        # SECTION 11: Data Quality & Sources
        writer.writerow(['DATA QUALITY & SOURCES'])
        writer.writerow(['Historical Records', data['data_quality']['historical_records']])
        writer.writerow(['Data Source', data['data_quality']['data_source']])
        writer.writerow(['AI Model', data['data_quality']['model']])
        writer.writerow(['Last Data Date', data['data_quality']['last_data_date']])
        writer.writerow([])
        
        writer.writerow(['=' * 100])
        writer.writerow(['END OF REPORT'])
        writer.writerow(['=' * 100])
        
        # Create response
        response = make_response(output.getvalue())
        filename = f'monsoon_forecast_COMPLETE_{data["location"]["name"].replace(" ", "_")}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        response.headers['Content-Type'] = 'text/csv'
        
        return response
        
    except Exception as e:
        print(f"CSV Export Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/json', methods=['POST'])
def export_json():
    """Export COMPLETE forecast data as JSON with ALL NASA data"""
    try:
        data = request.json
        
        # Create comprehensive export data
        export_data = {
            'report_metadata': {
                    'report_generated': datetime.now().isoformat(),
                    'report_type': 'Complete Canada Rainfall Forecast with Historical Data',
                    'data_source': 'NASA POWER API',
                    'ai_model': 'XGBoost Machine Learning'
                },
            'location': data['location'],
            'forecast_summary': data['forecast'],
            'daily_forecast': data['daily_forecast'],
            'current_weather': data['current_weather'],
            'recommendations': {
                'alert_level': data['advice']['level'],
                'message': data['advice']['message'],
                'advice': data['advice']['advice'],
                'timeline': data['advice']['timeline'],
                'risk_level': data['advice']['risk_level'],
                'season': data['advice']['season'],
                'season_context': data['advice']['season_context'],
                'recommended_crops': data['advice']['crops'],
                'action_items': data['advice']['actions']
            },
            'data_quality': data['data_quality']
        }
        
        # Add complete historical data (last 30 days from NASA)
        if 'export_data' in data and 'historical_data' in data['export_data']:
            export_data['historical_weather_data'] = {
                'description': 'Last 30 days of weather data from NASA POWER satellite',
                'data_points': len(data['export_data']['historical_data']),
                'records': data['export_data']['historical_data']
            }
        
        # Add complete future predictions
        if 'export_data' in data and 'predictions' in data['export_data']:
            predictions_list = []
            for pred in data['export_data']['predictions']:
                predictions_list.append({
                    'date': str(pred.get('date', '')),
                    'probability': pred.get('probability', 0),
                    'prediction': 'Rain Likely' if pred.get('prediction', 0) == 1 else 'Dry Conditions',
                    'weather_forecast': pred.get('weather', {})
                })
            
            export_data['future_predictions'] = {
                'description': 'AI-generated weather predictions',
                'prediction_count': len(predictions_list),
                'predictions': predictions_list
            }
        
        # Create formatted JSON
        json_output = json.dumps(export_data, indent=2, default=str)
        
        # Create response
        response = make_response(json_output)
        filename = f'monsoon_forecast_COMPLETE_{data["location"]["name"].replace(" ", "_")}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        response.headers['Content-Type'] = 'application/json'
        
        return response
        
    except Exception as e:
        print(f"JSON Export Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/raw-nasa-data', methods=['POST'])
def export_raw_nasa_data():
    """Export RAW NASA POWER data (up to 180 days) as CSV"""
    try:
        data = request.json
        latitude = float(data.get('latitude'))
        longitude = float(data.get('longitude'))
        location_name = data.get('location_name', 'Unknown')
        
        print(f"📥 Exporting raw NASA data for {location_name}")
        
        # Fetch FULL 180 days of historical data
        df = NASAPowerAPI.fetch_clean_data(latitude, longitude, days=180)
        
        if df is None or len(df) < 1:
            return jsonify({'error': 'Unable to fetch NASA data'}), 500
        
        # Create CSV
        output = StringIO()
        writer = csv.writer(output)
        
        # Header information
        writer.writerow(['RAW NASA POWER SATELLITE DATA'])
        writer.writerow(['Location', location_name])
        writer.writerow(['Latitude', latitude])
        writer.writerow(['Longitude', longitude])
        writer.writerow(['Data Source', 'NASA POWER API (POWER Project)'])
        writer.writerow(['Data Points', len(df)])
        writer.writerow(['Date Range', f"{df['date'].min()} to {df['date'].max()}"])
        writer.writerow(['Downloaded', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        
        # Column headers
        writer.writerow(['Date', 'Temperature (°C)', 'Humidity (%)', 'Rainfall (mm)', 'Wind Speed (m/s)', 'Pressure (kPa)'])
        
        # Write all data
        for _, row in df.iterrows():
            writer.writerow([
                row['date'].strftime('%Y-%m-%d') if hasattr(row['date'], 'strftime') else str(row['date']),
                f"{row.get('temperature', 0):.2f}",
                f"{row.get('humidity', 0):.2f}",
                f"{row.get('rainfall', 0):.2f}",
                f"{row.get('wind_speed', 0):.2f}",
                f"{row.get('pressure', 0):.2f}"
            ])
        
        # Create response
        response = make_response(output.getvalue())
        filename = f'NASA_RAW_DATA_{location_name.replace(" ", "_")}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        response.headers['Content-Type'] = 'text/csv'
        
        print(f"✅ Exported {len(df)} records")
        return response
        
    except Exception as e:
        print(f"Raw NASA Export Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
    

if __name__ == '__main__':
    print("\n" + "="*70)
    print("  AI-DRIVEN MONSOON FORECASTING API")
    print("     ADVANCED WEATHER SIMULATION ENGINE")
    print("="*70)
    print(" Starting Flask server...")
    print(" API: http://localhost:5000")
    print(" Dashboard: http://localhost:5000")
    print("="*70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)