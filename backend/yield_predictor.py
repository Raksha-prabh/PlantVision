"""
backend/yield_predictor.py
Yield prediction module for JasmineVision.

Prerequisite: run generate_yield_dataset.py then train_yield_model.py first,
so models/yield_model.pkl exists.

This file defines a FastAPI router; it gets included into backend/main.py,
the same way weather_soil.py was.
"""

import os
import joblib
import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter()

MODEL_PATH = os.path.join("models", "yield_model.pkl")
yield_model = None


class YieldInput(BaseModel):
    disease: Literal["healthy", "multiple", "rust"]
    disease_confidence: float = Field(..., ge=0, le=1)
    temperature_c: float
    humidity_percent: float = Field(..., ge=0, le=100)
    rainfall_mm: float = Field(..., ge=0)
    soil_ph: float = Field(..., ge=0, le=14)
    soil_moisture_percent: float = Field(..., ge=0, le=100)


def load_yield_model():
    global yield_model
    if not os.path.exists(MODEL_PATH):
        print(f"WARNING: Yield model not found at {MODEL_PATH}. /predict will fail.")
        return
    yield_model = joblib.load(MODEL_PATH)
    print(f"Yield model loaded from {MODEL_PATH}")


@router.post("/api/yield/predict")
def predict_yield(payload: YieldInput):
    if yield_model is None:
        raise HTTPException(status_code=503, detail="Yield model not loaded on server.")

    input_df = pd.DataFrame([{
        "disease": payload.disease,
        "disease_confidence": payload.disease_confidence,
        "temperature_c": payload.temperature_c,
        "humidity_percent": payload.humidity_percent,
        "rainfall_mm": payload.rainfall_mm,
        "soil_ph": payload.soil_ph,
        "soil_moisture_percent": payload.soil_moisture_percent,
    }])

    predicted_yield = float(yield_model.predict(input_df)[0])
    predicted_yield = max(0.0, round(predicted_yield, 3))

    # Rough weekly-to-monthly projection for a more farmer-relevant figure
    monthly_estimate = round(predicted_yield * 4.3, 2)

    return {
        "predicted_yield_kg_per_plant_per_week": predicted_yield,
        "predicted_yield_kg_per_plant_per_month": monthly_estimate,
        "inputs_used": payload.dict(),
        "note": "Estimate based on a model trained on representative/synthetic "
                "data due to the lack of a public jasmine yield dataset. "
                "Treat as a directional guide, not an exact forecast.",
    }
