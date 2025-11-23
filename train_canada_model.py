"""
train_canada_model.py

Scaffold for training a Canada-specific rainfall prediction model.

This script provides helper functions to:
- fetch NASA POWER data for given lat/lon ranges
- construct features (uses same feature function from app.py if available)
- train a simple XGBoost classifier/regressor and save model artefacts

NOTES:
- This is a scaffold. You will need labeled target data (e.g., daily rainfall > threshold)
  or a procedure to derive labels from NASA POWER data to train a classifier.
- Training may require more compute and data; consider sampling and feature selection.

Run: `python train_canada_model.py --help` for options.
"""

import argparse
import os
import joblib
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Optional: import feature creator from app.py
try:
    from app import create_prediction_features
    print('Imported create_prediction_features from app.py')
except Exception:
    # If import fails (e.g., app has heavy side-effects), we redefine a minimal wrapper
    def create_prediction_features(df):
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        df['month'] = df['date'].dt.month
        df['day_of_year'] = df['date'].dt.dayofyear
        df = df.ffill().bfill().fillna(0)
        return df


def fetch_nasa_power(lat, lon, days=365):
    """Fetch data using NASA POWER (simple wrapper).
    Returns a pandas DataFrame with columns: date, rainfall, temperature, humidity, wind_speed, pressure
    """
    import requests
    BASE_URL = 'https://power.larc.nasa.gov/api/temporal/daily/point'
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    params = {
        'parameters': 'PRECTOTCORR,T2M,RH2M,WS10M,PS',
        'community': 'ag',
        'longitude': lon,
        'latitude': lat,
        'start': start_date.strftime('%Y%m%d'),
        'end': end_date.strftime('%Y%m%d'),
        'format': 'JSON'
    }
    r = requests.get(BASE_URL, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    parameter_data = data['properties']['parameter']
    dates = list(parameter_data['PRECTOTCORR'].keys())
    records = []
    for d in dates:
        rec = {'date': datetime.strptime(d, '%Y%m%d')}
        rec['rainfall'] = parameter_data['PRECTOTCORR'].get(d, np.nan)
        rec['temperature'] = parameter_data['T2M'].get(d, np.nan)
        rec['humidity'] = parameter_data['RH2M'].get(d, np.nan)
        rec['wind_speed'] = parameter_data['WS10M'].get(d, np.nan)
        rec['pressure'] = parameter_data['PS'].get(d, np.nan)
        records.append(rec)
    df = pd.DataFrame(records)
    # basic cleaning
    df = df.sort_values('date').reset_index(drop=True)
    df = df.ffill().bfill().fillna(0)
    return df


def train_example(lat, lon, out_dir='models', days=365):
    """Example training run for a single location.
    This creates a simple label: rain tomorrow > 5mm (binary classification).
    """
    os.makedirs(out_dir, exist_ok=True)
    df = fetch_nasa_power(lat, lon, days=days)
    df = create_prediction_features(df)

    # Create a simple label: whether next-day rainfall > 5mm
    df['rain_tomorrow'] = df['rainfall'].shift(-1)
    df['target'] = (df['rain_tomorrow'] > 5).astype(int)
    df = df.dropna(subset=['target'])

    feature_cols = [c for c in df.columns if c not in ('date','rain_tomorrow','target')]
    X = df[feature_cols]
    y = df['target']

    # Time-series cross-validation to estimate performance
    try:
        from sklearn.model_selection import TimeSeriesSplit
        from sklearn.metrics import roc_auc_score, average_precision_score
        from sklearn.ensemble import RandomForestClassifier
    except Exception:
        TimeSeriesSplit = None

    if TimeSeriesSplit is not None and len(X) > 50:
        tscv = TimeSeriesSplit(n_splits=4)
        xgb_scores = []
        xgb_pr = []
        rf_scores = []
        rf_pr = []
        import xgboost as xgb
        for train_idx, test_idx in tscv.split(X):
            X_tr, X_val = X.iloc[train_idx], X.iloc[test_idx]
            y_tr, y_val = y.iloc[train_idx], y.iloc[test_idx]

            xclf = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=100)
            xclf.fit(X_tr, y_tr)
            xprobs = xclf.predict_proba(X_val)[:,1]
            if len(set(y_val)) > 1:
                xgb_scores.append(roc_auc_score(y_val, xprobs))
                xgb_pr.append(average_precision_score(y_val, xprobs))

            rf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
            rf.fit(X_tr, y_tr)
            rprobs = rf.predict_proba(X_val)[:,1]
            if len(set(y_val)) > 1:
                rf_scores.append(roc_auc_score(y_val, rprobs))
                rf_pr.append(average_precision_score(y_val, rprobs))

        def mean_or_none(l):
            return float(np.mean(l)) if l else None

        print('CV XGBoost ROC AUC:', mean_or_none(xgb_scores), 'PR-AUC:', mean_or_none(xgb_pr))
        print('CV RF ROC AUC:', mean_or_none(rf_scores), 'PR-AUC:', mean_or_none(rf_pr))

    # Simple train/test contiguous split for final model
    split = int(len(X)*0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    # Train a simple XGBoost classifier
    try:
        import xgboost as xgb
    except Exception:
        raise RuntimeError('xgboost is required to train the model')

    clf = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', n_estimators=100)
    clf.fit(X_train, y_train)

    # Save model and feature names (Canada-prefixed)
    joblib.dump(clf, os.path.join(out_dir, 'canada_rain_model_xgboost.pkl'))
    joblib.dump(feature_cols, os.path.join(out_dir, 'canada_feature_names_xgboost.pkl'))

    # Basic eval on holdout
    preds = clf.predict_proba(X_test)[:,1]
    try:
        from sklearn.metrics import roc_auc_score
        auc = roc_auc_score(y_test, preds) if len(set(y_test))>1 else None
    except Exception:
        auc = None
    print('Training complete. Holdout AUC:', auc)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Train a Canada rainfall model (scaffold).')
    parser.add_argument('--lat', type=float, default=43.6532, help='Latitude')
    parser.add_argument('--lon', type=float, default=-79.3832, help='Longitude')
    parser.add_argument('--days', type=int, default=365, help='Days of historical data to fetch')
    parser.add_argument('--out', type=str, default='models', help='Output directory for model files')
    args = parser.parse_args()

    train_example(args.lat, args.lon, out_dir=args.out, days=args.days)
