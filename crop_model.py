"""
🌾 Crop Recommendation Model for Canada
Train ML model to predict best crops based on weather conditions
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import joblib
import warnings
warnings.filterwarnings('ignore')

# Canadian Crop Database with growing conditions
CANADIAN_CROPS = {
    'Wheat': {
        'temp_min': 10, 'temp_max': 25,
        'rainfall_min': 30, 'rainfall_max': 90,
        'humidity_min': 50, 'humidity_max': 70,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta', 'Manitoba', 'Ontario']
    },
    'Barley': {
        'temp_min': 8, 'temp_max': 22,
        'rainfall_min': 25, 'rainfall_max': 80,
        'humidity_min': 45, 'humidity_max': 70,
        'season': ['Spring', 'Summer'],
        'provinces': ['Alberta', 'Saskatchewan', 'Manitoba']
    },
    'Canola': {
        'temp_min': 10, 'temp_max': 27,
        'rainfall_min': 35, 'rainfall_max': 65,
        'humidity_min': 50, 'humidity_max': 75,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta', 'Manitoba']
    },
    'Corn': {
        'temp_min': 15, 'temp_max': 30,
        'rainfall_min': 50, 'rainfall_max': 100,
        'humidity_min': 60, 'humidity_max': 80,
        'season': ['Summer'],
        'provinces': ['Ontario', 'Quebec', 'Manitoba']
    },
    'Soybeans': {
        'temp_min': 18, 'temp_max': 30,
        'rainfall_min': 45, 'rainfall_max': 100,
        'humidity_min': 60, 'humidity_max': 85,
        'season': ['Summer'],
        'provinces': ['Ontario', 'Quebec', 'Manitoba']
    },
    'Oats': {
        'temp_min': 7, 'temp_max': 20,
        'rainfall_min': 30, 'rainfall_max': 85,
        'humidity_min': 50, 'humidity_max': 70,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta', 'Manitoba', 'Ontario']
    },
    'Potatoes': {
        'temp_min': 15, 'temp_max': 25,
        'rainfall_min': 50, 'rainfall_max': 120,
        'humidity_min': 65, 'humidity_max': 85,
        'season': ['Summer', 'Fall'],
        'provinces': ['Prince Edward Island', 'New Brunswick', 'Manitoba', 'Alberta']
    },
    'Peas': {
        'temp_min': 10, 'temp_max': 22,
        'rainfall_min': 30, 'rainfall_max': 70,
        'humidity_min': 50, 'humidity_max': 75,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta', 'Manitoba']
    },
    'Lentils': {
        'temp_min': 12, 'temp_max': 28,
        'rainfall_min': 25, 'rainfall_max': 65,
        'humidity_min': 45, 'humidity_max': 70,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta']
    },
    'Hay': {
        'temp_min': 8, 'temp_max': 25,
        'rainfall_min': 40, 'rainfall_max': 100,
        'humidity_min': 55, 'humidity_max': 80,
        'season': ['Spring', 'Summer', 'Fall'],
        'provinces': ['Ontario', 'Quebec', 'Alberta', 'Saskatchewan', 'Manitoba']
    },
    'Flax': {
        'temp_min': 10, 'temp_max': 25,
        'rainfall_min': 30, 'rainfall_max': 70,
        'humidity_min': 45, 'humidity_max': 65,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Manitoba']
    },
    'Mustard': {
        'temp_min': 10, 'temp_max': 27,
        'rainfall_min': 25, 'rainfall_max': 60,
        'humidity_min': 40, 'humidity_max': 65,
        'season': ['Spring', 'Summer'],
        'provinces': ['Saskatchewan', 'Alberta']
    },
    'Sunflower': {
        'temp_min': 15, 'temp_max': 30,
        'rainfall_min': 40, 'rainfall_max': 80,
        'humidity_min': 50, 'humidity_max': 70,
        'season': ['Summer'],
        'provinces': ['Manitoba', 'Saskatchewan']
    },
    'Sugar Beets': {
        'temp_min': 15, 'temp_max': 28,
        'rainfall_min': 50, 'rainfall_max': 110,
        'humidity_min': 60, 'humidity_max': 80,
        'season': ['Summer', 'Fall'],
        'provinces': ['Alberta', 'Manitoba']
    },
    'Vegetables': {
        'temp_min': 15, 'temp_max': 28,
        'rainfall_min': 40, 'rainfall_max': 100,
        'humidity_min': 60, 'humidity_max': 85,
        'season': ['Summer'],
        'provinces': ['Ontario', 'Quebec', 'British Columbia']
    }
}

def generate_training_data():
    """Generate synthetic training data based on crop requirements"""
    data = []
    
    for crop, conditions in CANADIAN_CROPS.items():
        # Generate 500 samples per crop with variations
        for _ in range(500):
            # Temperature (with some noise)
            temp = np.random.uniform(
                conditions['temp_min'] - 3, 
                conditions['temp_max'] + 3
            )
            
            # Rainfall (monthly average in mm)
            rainfall = np.random.uniform(
                conditions['rainfall_min'] - 10, 
                conditions['rainfall_max'] + 10
            )
            
            # Humidity
            humidity = np.random.uniform(
                conditions['humidity_min'] - 5, 
                conditions['humidity_max'] + 5
            )
            
            # Season encoding
            season = np.random.choice(conditions['season'])
            season_encoded = {'Spring': 1, 'Summer': 2, 'Fall': 3, 'Winter': 4}[season]
            
            # Derived features
            temp_rainfall_ratio = temp / (rainfall + 1)
            humidity_temp_index = humidity * temp / 100
            
            # Growing degree days approximation
            gdd = max(0, temp - 5) * 30  # Monthly GDD
            
            # Rainfall category
            if rainfall < 30:
                rainfall_cat = 1  # Low
            elif rainfall < 60:
                rainfall_cat = 2  # Medium
            elif rainfall < 90:
                rainfall_cat = 3  # High
            else:
                rainfall_cat = 4  # Very High
            
            data.append({
                'temperature': temp,
                'rainfall': rainfall,
                'humidity': humidity,
                'season': season_encoded,
                'temp_rainfall_ratio': temp_rainfall_ratio,
                'humidity_temp_index': humidity_temp_index,
                'growing_degree_days': gdd,
                'rainfall_category': rainfall_cat,
                'crop': crop
            })
    
    return pd.DataFrame(data)

def train_crop_model():
    """Train Random Forest model for crop recommendation"""
    print("🌾 TRAINING CROP RECOMMENDATION MODEL")
    print("="*60)
    
    # Generate training data
    print("📊 Generating training data...")
    df = generate_training_data()
    print(f"✅ Generated {len(df)} samples for {df['crop'].nunique()} crops")
    
    # Prepare features and target
    feature_columns = [
        'temperature', 'rainfall', 'humidity', 'season',
        'temp_rainfall_ratio', 'humidity_temp_index',
        'growing_degree_days', 'rainfall_category'
    ]
    
    X = df[feature_columns]
    y = df['crop']
    
    # Encode crop labels
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    print(f"📈 Training set: {len(X_train)} samples")
    print(f"📉 Test set: {len(X_test)} samples")
    
    # Train Random Forest model
    print("\n🚀 Training Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model Accuracy: {accuracy:.3f}")
    print("\n📊 Classification Report:")
    print(classification_report(
        y_test, y_pred, 
        target_names=label_encoder.classes_,
        zero_division=0
    ))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n🔍 Feature Importance:")
    print(feature_importance.to_string(index=False))
    
    # Save model and metadata
    model_data = {
        'model': model,
        'label_encoder': label_encoder,
        'feature_columns': feature_columns,
        'crop_database': CANADIAN_CROPS,
        'accuracy': accuracy,
        'training_date': pd.Timestamp.now()
    }
    
    joblib.dump(model_data, 'models/crop_recommendation_model.pkl')
    print("\n💾 Model saved: models/crop_recommendation_model.pkl")
    
    return model_data

def predict_crops(temperature, rainfall, humidity, season='Summer', top_n=5):
    """
    Predict top N suitable crops based on weather conditions
    
    Parameters:
    - temperature: average temperature (°C)
    - rainfall: monthly rainfall (mm)
    - humidity: relative humidity (%)
    - season: Spring, Summer, Fall, or Winter
    - top_n: number of top crops to return
    """
    try:
        model_data = joblib.load('models/crop_recommendation_model.pkl')
    except:
        print("❌ Model not found. Run train_crop_model() first.")
        return None
    
    model = model_data['model']
    label_encoder = model_data['label_encoder']
    feature_columns = model_data['feature_columns']
    
    # Encode season
    season_map = {'Spring': 1, 'Summer': 2, 'Fall': 3, 'Winter': 4}
    season_encoded = season_map.get(season, 2)
    
    # Calculate derived features
    temp_rainfall_ratio = temperature / (rainfall + 1)
    humidity_temp_index = humidity * temperature / 100
    gdd = max(0, temperature - 5) * 30
    
    if rainfall < 30:
        rainfall_cat = 1
    elif rainfall < 60:
        rainfall_cat = 2
    elif rainfall < 90:
        rainfall_cat = 3
    else:
        rainfall_cat = 4
    
    # Create feature vector
    features = pd.DataFrame([{
        'temperature': temperature,
        'rainfall': rainfall,
        'humidity': humidity,
        'season': season_encoded,
        'temp_rainfall_ratio': temp_rainfall_ratio,
        'humidity_temp_index': humidity_temp_index,
        'growing_degree_days': gdd,
        'rainfall_category': rainfall_cat
    }])
    
    # Get prediction probabilities
    probabilities = model.predict_proba(features)[0]
    
    # Get top N crops
    top_indices = np.argsort(probabilities)[-top_n:][::-1]
    top_crops = []
    
    for idx in top_indices:
        crop_name = label_encoder.inverse_transform([idx])[0]
        confidence = probabilities[idx] * 100
        top_crops.append({
            'crop': crop_name,
            'confidence': round(confidence, 1),
            'conditions': CANADIAN_CROPS[crop_name]
        })
    
    return top_crops

def main():
    """Main execution"""
    import os
    os.makedirs('models', exist_ok=True)
    
    # Train model
    model_data = train_crop_model()
    
    # Test predictions
    print("\n" + "="*60)
    print("🧪 TESTING CROP PREDICTIONS")
    print("="*60)
    
    test_conditions = [
        {'temp': 20, 'rain': 50, 'humid': 65, 'season': 'Summer'},
        {'temp': 15, 'rain': 80, 'humid': 75, 'season': 'Summer'},
        {'temp': 12, 'rain': 40, 'humid': 55, 'season': 'Spring'},
    ]
    
    for conditions in test_conditions:
        print(f"\n📍 Conditions: {conditions['temp']}°C, {conditions['rain']}mm rain, {conditions['humid']}% humidity, {conditions['season']}")
        crops = predict_crops(
            conditions['temp'], 
            conditions['rain'], 
            conditions['humid'], 
            conditions['season']
        )
        print("🌾 Top 3 Recommended Crops:")
        for i, crop in enumerate(crops[:3], 1):
            print(f"   {i}. {crop['crop']} ({crop['confidence']}% confidence)")
    
    print("\n🎉 TRAINING COMPLETED!")

if __name__ == "__main__":
    main()