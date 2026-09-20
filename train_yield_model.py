"""
train_yield_model.py
Trains a RandomForestRegressor to predict jasmine flower yield from
disease status + weather + soil inputs.

Prerequisite: run generate_yield_dataset.py first.

Run:
    python train_yield_model.py
"""

import os
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

DATA_PATH = os.path.join("data", "synthetic_yield_dataset.csv")
MODEL_PATH = os.path.join("models", "yield_model.pkl")

df = pd.read_csv(DATA_PATH)

FEATURES = [
    "disease", "disease_confidence", "temperature_c",
    "humidity_percent", "rainfall_mm", "soil_ph", "soil_moisture_percent",
]
TARGET = "yield_kg_per_plant_per_week"

X = df[FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# "disease" is categorical (healthy/multiple/rust) -> one-hot encode it;
# the rest are already numeric and pass through unchanged.
preprocessor = ColumnTransformer(
    transformers=[
        ("disease_onehot", OneHotEncoder(handle_unknown="ignore"), ["disease"]),
    ],
    remainder="passthrough",
)

model = Pipeline(steps=[
    ("preprocess", preprocessor),
    ("regressor", RandomForestRegressor(n_estimators=200, max_depth=8, random_state=42)),
])

model.fit(X_train, y_train)

preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
r2 = r2_score(y_test, preds)

print(f"Test MAE: {mae:.4f} kg/plant/week")
print(f"Test R^2: {r2:.4f}")

os.makedirs("models", exist_ok=True)
joblib.dump(model, MODEL_PATH)
print(f"Model saved to {MODEL_PATH}")
