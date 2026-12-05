"""
backend/weather_soil.py
Weather + soil risk assessment module for PlantVision.

Uses Open-Meteo (https://open-meteo.com) - free, no API key required.
This file defines a FastAPI router; it gets included into backend/main.py.
"""

from typing import Optional

import requests
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.auth import get_optional_user
from backend.database import get_db
from backend.farm_memory import get_owned_farm, record_environment_reading
from backend.models_db import User

router = APIRouter()

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Reasonable ranges for jasmine cultivation - used for the rule-based risk logic below.
IDEAL_SOIL_PH_RANGE = (6.0, 7.5)
IDEAL_SOIL_MOISTURE_RANGE = (40, 60)   # percent
HIGH_HUMIDITY_THRESHOLD = 70            # percent - favours fungal disease (e.g. rust)
HIGH_RAIN_THRESHOLD_MM = 5.0             # mm in next 24h


class SoilInput(BaseModel):
    location: str = Field(..., description="City/district name, e.g. 'Mangaluru'")
    soil_ph: float = Field(..., ge=0, le=14)
    soil_moisture: float = Field(..., ge=0, le=100, description="Percent")
    farm_id: Optional[int] = None


def geocode_location(location: str):
    resp = requests.get(GEOCODE_URL, params={"name": location, "count": 1}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    results = data.get("results")
    if not results:
        raise HTTPException(status_code=404, detail=f"Could not find location: {location}")
    r = results[0]
    return r["latitude"], r["longitude"], r.get("name", location)


def fetch_weather(lat: float, lon: float):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation",
        "daily": "precipitation_sum",
        "forecast_days": 1,
        "timezone": "auto",
    }
    resp = requests.get(FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def assess_risk(temperature: float, humidity: float, rain_forecast_mm: float,
                 soil_ph: float, soil_moisture: float):
    """
    Simple rule-based risk scoring (0-100).
    NOTE: This is a first-version heuristic, not a trained model. It exists so the
    yield-prediction module (Step 5) has a concrete risk signal to combine with
    disease detection output. Documented as a design decision in the SRS.
    """
    score = 0
    reasons = []

    if humidity >= HIGH_HUMIDITY_THRESHOLD:
        score += 35
        reasons.append(f"High humidity ({humidity}%) favours fungal disease spread.")

    if rain_forecast_mm >= HIGH_RAIN_THRESHOLD_MM:
        score += 25
        reasons.append(f"Significant rainfall expected ({rain_forecast_mm} mm) increasing leaf wetness.")

    if not (IDEAL_SOIL_PH_RANGE[0] <= soil_ph <= IDEAL_SOIL_PH_RANGE[1]):
        score += 20
        reasons.append(f"Soil pH ({soil_ph}) is outside the ideal range {IDEAL_SOIL_PH_RANGE} for jasmine.")

    if not (IDEAL_SOIL_MOISTURE_RANGE[0] <= soil_moisture <= IDEAL_SOIL_MOISTURE_RANGE[1]):
        score += 20
        reasons.append(f"Soil moisture ({soil_moisture}%) is outside the ideal range {IDEAL_SOIL_MOISTURE_RANGE}%.")

    if 20 <= temperature <= 30 and humidity >= HIGH_HUMIDITY_THRESHOLD:
        score += 10
        reasons.append("Temperature range is favourable for fungal growth combined with high humidity.")

    score = min(score, 100)

    if score >= 60:
        level = "High"
    elif score >= 30:
        level = "Moderate"
    else:
        level = "Low"

    if not reasons:
        reasons.append("Current weather and soil conditions are within a healthy range for jasmine.")

    return {"risk_score": score, "risk_level": level, "reasons": reasons}


@router.post("/api/advisory/weather-soil")
def weather_soil_advisory(
    payload: SoilInput,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if payload.farm_id is not None and current_user is None:
        raise HTTPException(status_code=401, detail="Log in to save a reading to a farm.")
    if payload.farm_id is not None:
        get_owned_farm(db, payload.farm_id, current_user.id)

    lat, lon, resolved_name = geocode_location(payload.location)
    weather = fetch_weather(lat, lon)

    current = weather.get("current", {})
    daily = weather.get("daily", {})

    temperature = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    rain_forecast = (daily.get("precipitation_sum") or [0])[0]

    risk = assess_risk(
        temperature=temperature,
        humidity=humidity,
        rain_forecast_mm=rain_forecast,
        soil_ph=payload.soil_ph,
        soil_moisture=payload.soil_moisture,
    )

    result = {
        "location": resolved_name,
        "weather": {
            "temperature_c": temperature,
            "humidity_percent": humidity,
            "rain_forecast_mm": rain_forecast,
        },
        "soil": {
            "ph": payload.soil_ph,
            "moisture_percent": payload.soil_moisture,
        },
        "risk_assessment": risk,
    }

    if current_user is not None:
        try:
            reading = record_environment_reading(
                db,
                user_id=current_user.id,
                farm_id=payload.farm_id,
                temperature=temperature,
                humidity=humidity,
                rainfall=rain_forecast,
                soil_ph=payload.soil_ph,
                soil_moisture=payload.soil_moisture,
                source="weather_api",
            )
            if reading is not None:
                result["farm_environment_record_id"] = reading.id
        except Exception:
            db.rollback()

    return result
