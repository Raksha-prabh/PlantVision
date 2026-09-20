"""
generate_yield_dataset.py
Creates a synthetic dataset linking disease status + weather + soil to jasmine
flower yield (kg per plant per week), based on domain-reasonable assumptions.

WHY SYNTHETIC: No public dataset links jasmine disease severity, weather, and
soil conditions to actual flower yield. This is documented as a data
limitation in the SRS (Section 3.2.7) and literature review (Section 2.4).
This script exists to give the regression pipeline real data to train on,
producing a genuine baseline model - not to fabricate a false claim of
real-world yield accuracy. Replace this with real farm data if it becomes
available, without changing any downstream code.

Run:
    python generate_yield_dataset.py
"""

import numpy as np
import pandas as pd
import os

np.random.seed(42)
N_SAMPLES = 3000

# ---- Assumptions (documented) ----
# Base healthy yield: ~0.4-0.6 kg/plant/week under ideal conditions.
# Disease reduces yield: rust more severe than "multiple" (mixed/early symptoms).
# Ideal soil pH: 6.0-7.5, ideal soil moisture: 40-60%.
# High humidity (>70%) + high temp (25-32C) slightly boosts flowering if plant
# is healthy, but compounds yield loss if diseased (fungal stress).
DISEASE_YIELD_MULTIPLIER = {
    "healthy": 1.00,
    "multiple": 0.65,
    "rust": 0.45,
}

def soil_penalty(ph, moisture):
    ph_penalty = 0.0 if 6.0 <= ph <= 7.5 else min(0.25, abs(ph - 6.75) * 0.08)
    moisture_penalty = 0.0 if 40 <= moisture <= 60 else min(0.25, abs(moisture - 50) * 0.006)
    return ph_penalty + moisture_penalty

def weather_factor(temperature, humidity, rainfall):
    # Ideal jasmine flowering temp ~ 20-30C
    temp_factor = 1.0 - min(0.3, abs(temperature - 25) * 0.02)
    # Excess rainfall (>15mm) can damage open flowers
    rain_penalty = min(0.2, max(0, rainfall - 15) * 0.01)
    return max(0.5, temp_factor - rain_penalty), humidity


rows = []
diseases = list(DISEASE_YIELD_MULTIPLIER.keys())

for _ in range(N_SAMPLES):
    disease = np.random.choice(diseases, p=[0.4, 0.3, 0.3])
    confidence = np.clip(np.random.normal(0.88, 0.08), 0.5, 0.99)

    temperature = np.random.normal(27, 4)          # deg C
    humidity = np.random.uniform(40, 95)             # %
    rainfall = np.random.exponential(6)               # mm/day, mostly low with occasional spikes
    soil_ph = np.random.normal(6.6, 0.7)
    soil_moisture = np.random.normal(50, 15)

    base_yield = 0.5  # kg/plant/week under ideal healthy conditions
    disease_mult = DISEASE_YIELD_MULTIPLIER[disease]

    weather_mult, humidity_val = weather_factor(temperature, humidity, rainfall)
    penalty = soil_penalty(soil_ph, soil_moisture)

    # High humidity compounds disease damage specifically
    humidity_disease_penalty = 0.0
    if disease != "healthy" and humidity_val > 70:
        humidity_disease_penalty = 0.10

    predicted_yield = base_yield * disease_mult * weather_mult
    predicted_yield -= (penalty + humidity_disease_penalty) * base_yield
    predicted_yield += np.random.normal(0, 0.03)   # measurement noise
    predicted_yield = max(0.02, predicted_yield)

    rows.append({
        "disease": disease,
        "disease_confidence": round(confidence, 3),
        "temperature_c": round(temperature, 1),
        "humidity_percent": round(humidity_val, 1),
        "rainfall_mm": round(rainfall, 1),
        "soil_ph": round(soil_ph, 2),
        "soil_moisture_percent": round(soil_moisture, 1),
        "yield_kg_per_plant_per_week": round(predicted_yield, 3),
    })

df = pd.DataFrame(rows)
os.makedirs("data", exist_ok=True)
df.to_csv(os.path.join("data", "synthetic_yield_dataset.csv"), index=False)
print(f"Saved {len(df)} rows to data/synthetic_yield_dataset.csv")
print(df.describe())
