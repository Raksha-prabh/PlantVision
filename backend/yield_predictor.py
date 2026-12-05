"""
backend/yield_predictor.py
Yield prediction module for PlantVision.

Prerequisite: run generate_yield_dataset.py then train_yield_model.py first,
so models/yield_model.pkl exists.

This file defines a FastAPI router; it gets included into backend/main.py,
the same way weather_soil.py was.
"""

import os
import joblib
import pandas as pd
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Literal, Optional
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth import get_optional_user
from backend.farm_memory import get_owned_farm, record_environment_reading, record_prediction
from backend.models_db import User

router = APIRouter()

MODEL_PATH = os.path.join("models", "yield_model.pkl")
YIELD_MODEL_VERSION = "randomforest-pkl-v1"
yield_model = None


class YieldInput(BaseModel):
    disease: Literal["healthy", "multiple", "rust"]
    disease_confidence: float = Field(..., ge=0, le=1)
    temperature_c: float
    humidity_percent: float = Field(..., ge=0, le=100)
    rainfall_mm: float = Field(..., ge=0)
    soil_ph: float = Field(..., ge=0, le=14)
    soil_moisture_percent: float = Field(..., ge=0, le=100)
    farm_id: Optional[int] = None


def load_yield_model():
    global yield_model
    if not os.path.exists(MODEL_PATH):
        print(f"WARNING: Yield model not found at {MODEL_PATH}. /predict will fail.")
        return
    yield_model = joblib.load(MODEL_PATH)
    print(f"Yield model loaded from {MODEL_PATH}")


@router.post("/api/yield/predict")
def predict_yield(
    payload: YieldInput,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if payload.farm_id is not None and current_user is None:
        raise HTTPException(status_code=401, detail="Log in to attach a prediction to a farm.")
    if payload.farm_id is not None:
        get_owned_farm(db, payload.farm_id, current_user.id)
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

    result = {
        "predicted_yield_kg_per_plant_per_week": predicted_yield,
        "predicted_yield_kg_per_plant_per_month": monthly_estimate,
        "inputs_used": payload.model_dump(exclude={"farm_id"}),
        "note": "This model was trained on representative/synthetic data because no "
                "public jasmine yield dataset exists. Each prediction is now stored "
                "with its inputs so a real harvest record can turn it into a live "
                "training row. Treat this estimate as a directional guide.",
    }

    if current_user is not None:
        try:
            prediction_record = record_prediction(
                db,
                user_id=current_user.id,
                farm_id=payload.farm_id,
                prediction_type="yield",
                predicted_result=str(predicted_yield),
                model_version=YIELD_MODEL_VERSION,
                summary=f"{predicted_yield} kg/plant/week ({monthly_estimate} kg/month)",
                details={
                    "predicted_value_weekly": predicted_yield,
                    "predicted_value_monthly": monthly_estimate,
                    "predicted_yield_kg_per_plant_per_week": predicted_yield,
                    "predicted_yield_kg_per_plant_per_month": monthly_estimate,
                    "disease": payload.disease,
                    "inputs_used": payload.model_dump(exclude={"farm_id"}),
                },
            )
            if prediction_record is not None:
                result["farm_record_id"] = prediction_record.id
            record_environment_reading(
                db,
                user_id=current_user.id,
                farm_id=payload.farm_id,
                temperature=payload.temperature_c,
                humidity=payload.humidity_percent,
                rainfall=payload.rainfall_mm,
                soil_ph=payload.soil_ph,
                soil_moisture=payload.soil_moisture_percent,
                source="ai",
            )
        except Exception:
            db.rollback()

    return result
