import sys
sys.path.insert(0, r'c:\Users\pritd\OneDrive\Desktop\finalprojectappapi_rename\finalprojectappapi')
import app
from datetime import datetime, timedelta

lat=43.6532
lon=-79.3832
print('Fetching NASA data...')
df = app.NASAPowerAPI.fetch_clean_data(lat, lon, days=180)
print('Rows:', None if df is None else len(df))
if df is None:
    print('Failed to fetch data; abort')
    sys.exit(1)

# use ADVANCED prediction
target_date = datetime.now() + timedelta(days=3)
print('Predicting...')
preds = app.predict_future_dates_ADVANCED(df, target_date, app.model, app.feature_names)
print('Predictions generated:', len(preds))
print('Target prediction:', preds[-1])
