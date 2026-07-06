import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import pickle

# Load data
df = pd.read_csv('data/crop_dataset.csv')

# Encode categorical
le_crop = LabelEncoder()
le_soil = LabelEncoder()
df['crop_type_encoded'] = le_crop.fit_transform(df['crop_type'])
df['soil_type_encoded'] = le_soil.fit_transform(df['soil_type'])

# Features
features = ['crop_type_encoded', 'temperature', 'rainfall', 'humidity', 'soil_type_encoded', 'nitrogen', 'phosphorus', 'potassium']
X = df[features]
y = df['yield']

# Train model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model and encoders
with open('models/yield_model.pkl', 'wb') as f:
    pickle.dump({'model': model, 'crop_encoder': le_crop, 'soil_encoder': le_soil}, f)

print("Model trained and saved.")