"""
train_yield_model.py
Trains a RandomForestRegressor to predict jasmine flower yield from
disease status + weather + soil inputs.

Prerequisite: run generate_yield_dataset.py first. If data/live_yield_dataset.csv
exists, its real harvest rows are combined with the synthetic baseline.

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

SYNTHETIC_PATH = os.path.join("data", "synthetic_yield_dataset.csv")
LIVE_PATH = os.path.join("data", "live_yield_dataset.csv")
COMBINED_PATH = os.path.join("data", "combined_yield_dataset.csv")
MODEL_PATH = os.path.join("models", "yield_model.pkl")

FEATURES = [
    "disease", "disease_confidence", "temperature_c",
    "humidity_percent", "rainfall_mm", "soil_ph", "soil_moisture_percent",
]
TARGET = "yield_kg_per_plant_per_week"


def load_training_frame():
    frames = []
    if os.path.exists(SYNTHETIC_PATH):
        frames.append(pd.read_csv(SYNTHETIC_PATH))
    if os.path.exists(LIVE_PATH):
        live = pd.read_csv(LIVE_PATH)
        if not live.empty:
            frames.append(live)
    if not frames:
        raise FileNotFoundError(
            f"Create {SYNTHETIC_PATH} or export {LIVE_PATH} before training."
        )

    df = pd.concat(frames, ignore_index=True)
    df["disease"] = df["disease"].astype(str).str.strip().str.lower()
    df = df[df["disease"].isin(["healthy", "multiple", "rust"])]
    for column in FEATURES[1:] + [TARGET]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    df = df.dropna(subset=FEATURES + [TARGET])

    os.makedirs("data", exist_ok=True)
    df.to_csv(COMBINED_PATH, index=False)
    return df


df = load_training_frame()
print(f"Training rows: {len(df)} (combined synthetic + live harvest records)")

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
