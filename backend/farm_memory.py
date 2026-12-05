"""Farm memory APIs: personal profiles, history, insights, harvests, and feedback."""

import json
from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.auth import get_current_user
from backend.database import get_db
from backend.evaluation import evaluate_disease
from backend.farm_intelligence import (
    build_insights,
    disease_history,
    monthly_environment_trends,
    weekly_environment_trends,
    yield_history,
)
from backend.models_db import (
    ActualHarvest,
    EnvironmentHistory,
    FarmerFeedback,
    Farm,
    FarmObservation,
    PredictionRecord,
    User,
)


router = APIRouter(prefix="/api/farms", tags=["farm-memory"])

SourceType = Literal["farmer", "sensor", "weather_api", "ai"]


class FarmCreate(BaseModel):
    farm_name: str = Field(..., min_length=2, max_length=150)
    location: Optional[str] = Field(None, max_length=255)
    crop_type: Optional[str] = Field(None, max_length=100)
    farm_size: Optional[float] = Field(None, ge=0)


class ObservationCreate(BaseModel):
    observation_type: str = Field(..., min_length=1, max_length=50)
    observation_value: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    observed_at: Optional[datetime] = None
    source: SourceType = "farmer"


class EnvironmentCreate(BaseModel):
    temperature: Optional[float] = Field(None, ge=-30, le=60)
    humidity: Optional[float] = Field(None, ge=0, le=100)
    rainfall: Optional[float] = Field(None, ge=0)
    soil_ph: Optional[float] = Field(None, ge=0, le=14)
    soil_moisture: Optional[float] = Field(None, ge=0, le=100)
    recorded_at: Optional[datetime] = None
    source: SourceType = "farmer"


class HarvestCreate(BaseModel):
    harvest_quantity: float = Field(..., gt=0)
    harvest_unit: Literal["kg", "g", "tonne"] = "kg"
    harvest_scope: Literal["per_plant_week", "per_plant_month", "farm_total"] = "per_plant_week"
    harvest_date: Optional[datetime] = None
    farmer_notes: Optional[str] = Field(None, max_length=2000)


class FeedbackCreate(BaseModel):
    prediction_id: Optional[int] = None
    feedback_type: Literal["agree", "disagree", "observation", "correction"]
    farmer_comment: Optional[str] = Field(None, max_length=2000)
    corrected_result: Optional[str] = Field(None, max_length=100)


def _iso(value):
    return value.isoformat() if value is not None else None


def _naive(value):
    if value is None:
        return datetime.now(timezone.utc).replace(tzinfo=None)
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def _farm_out(farm):
    return {
        "id": farm.id,
        "user_id": farm.user_id,
        "farm_name": farm.farm_name,
        "location": farm.location,
        "crop_type": farm.crop_type,
        "farm_size": farm.farm_size,
        "created_at": _iso(farm.created_at),
    }


def _observation_out(row):
    return {
        "id": row.id,
        "farm_id": row.farm_id,
        "observation_type": row.observation_type,
        "observation_value": row.observation_value,
        "description": row.description,
        "observed_at": _iso(row.observed_at),
        "source": row.source,
    }


def _environment_out(row):
    return {
        "id": row.id,
        "farm_id": row.farm_id,
        "temperature": row.temperature,
        "humidity": row.humidity,
        "rainfall": row.rainfall,
        "soil_ph": row.soil_ph,
        "soil_moisture": row.soil_moisture,
        "recorded_at": _iso(row.recorded_at),
        "source": row.source,
    }


def _prediction_out(row):
    return {
        "id": row.id,
        "farm_id": row.farm_id,
        "prediction_type": row.prediction_type or row.kind,
        "predicted_result": row.predicted_result,
        "confidence_score": row.confidence_score,
        "model_version": row.model_version,
        "prediction_date": _iso(row.prediction_date or row.created_at),
        "summary": row.summary,
    }


def _harvest_out(row):
    return {
        "id": row.id,
        "farm_id": row.farm_id,
        "harvest_quantity": row.harvest_quantity,
        "harvest_unit": row.harvest_unit,
        "harvest_scope": row.harvest_scope,
        "harvest_date": _iso(row.harvest_date),
        "farmer_notes": row.farmer_notes,
    }


def _feedback_out(row):
    return {
        "id": row.id,
        "farm_id": row.farm_id,
        "prediction_id": row.prediction_id,
        "feedback_type": row.feedback_type,
        "farmer_comment": row.farmer_comment,
        "corrected_result": row.corrected_result,
        "verification_status": row.verification_status,
        "created_at": _iso(row.created_at),
    }


def get_owned_farm(db: Session, farm_id: int, user_id: int):
    farm = db.query(Farm).filter(Farm.id == farm_id, Farm.user_id == user_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    return farm


def record_prediction(
    db: Session,
    user_id: int,
    farm_id: Optional[int],
    prediction_type: str,
    predicted_result: str,
    details: Optional[dict] = None,
    confidence_score: Optional[float] = None,
    model_version: Optional[str] = None,
    summary: Optional[str] = None,
):
    if farm_id is None:
        return None
    get_owned_farm(db, farm_id, user_id)
    record = PredictionRecord(
        user_id=user_id,
        farm_id=farm_id,
        kind=prediction_type,
        summary=(summary or f"{prediction_type}: {predicted_result}")[:255],
        details=json.dumps(details or {}),
        prediction_type=prediction_type,
        predicted_result=str(predicted_result),
        confidence_score=confidence_score,
        model_version=model_version,
        prediction_date=datetime.now(timezone.utc).replace(tzinfo=None),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def record_environment_reading(
    db: Session,
    user_id: int,
    farm_id: Optional[int],
    temperature=None,
    humidity=None,
    rainfall=None,
    soil_ph=None,
    soil_moisture=None,
    recorded_at=None,
    source="ai",
):
    if farm_id is None:
        return None
    get_owned_farm(db, farm_id, user_id)
    reading = EnvironmentHistory(
        farm_id=farm_id,
        temperature=temperature,
        humidity=humidity,
        rainfall=rainfall,
        soil_ph=soil_ph,
        soil_moisture=soil_moisture,
        recorded_at=_naive(recorded_at),
        source=source,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


def _load_farm_data(db: Session, farm_id: int):
    environment_rows = (
        db.query(EnvironmentHistory)
        .filter(EnvironmentHistory.farm_id == farm_id)
        .order_by(EnvironmentHistory.recorded_at.desc())
        .all()
    )
    observations = (
        db.query(FarmObservation)
        .filter(FarmObservation.farm_id == farm_id)
        .order_by(FarmObservation.observed_at.desc())
        .all()
    )
    predictions = (
        db.query(PredictionRecord)
        .filter(PredictionRecord.farm_id == farm_id)
        .order_by(PredictionRecord.prediction_date.desc(), PredictionRecord.id.desc())
        .all()
    )
    harvests = (
        db.query(ActualHarvest)
        .filter(ActualHarvest.farm_id == farm_id)
        .order_by(ActualHarvest.harvest_date.desc())
        .all()
    )
    feedback = (
        db.query(FarmerFeedback)
        .filter(FarmerFeedback.farm_id == farm_id)
        .order_by(FarmerFeedback.created_at.desc())
        .all()
    )
    return environment_rows, observations, predictions, harvests, feedback


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_farm(payload: FarmCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    farm = Farm(
        user_id=current_user.id,
        farm_name=payload.farm_name.strip(),
        location=payload.location,
        crop_type=payload.crop_type,
        farm_size=payload.farm_size,
    )
    try:
        db.add(farm)
        db.commit()
        db.refresh(farm)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not create the farm.")
    return _farm_out(farm)


@router.get("/")
def list_farms(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    farms = db.query(Farm).filter(Farm.user_id == current_user.id).order_by(Farm.id.desc()).all()
    return {"farms": [_farm_out(farm) for farm in farms]}


@router.get("/{farm_id}")
def get_farm(farm_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _farm_out(get_owned_farm(db, farm_id, current_user.id))


@router.post("/{farm_id}/observations", status_code=status.HTTP_201_CREATED)
def create_observation(
    farm_id: int,
    payload: ObservationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_farm(db, farm_id, current_user.id)
    observation = FarmObservation(
        farm_id=farm_id,
        observation_type=payload.observation_type,
        observation_value=payload.observation_value,
        description=payload.description,
        observed_at=_naive(payload.observed_at),
        source=payload.source,
    )
    try:
        db.add(observation)
        db.commit()
        db.refresh(observation)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not save the observation.")
    return _observation_out(observation)


@router.post("/{farm_id}/environment", status_code=status.HTTP_201_CREATED)
def create_environment_reading(
    farm_id: int,
    payload: EnvironmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_farm(db, farm_id, current_user.id)
    reading = EnvironmentHistory(
        farm_id=farm_id,
        temperature=payload.temperature,
        humidity=payload.humidity,
        rainfall=payload.rainfall,
        soil_ph=payload.soil_ph,
        soil_moisture=payload.soil_moisture,
        recorded_at=_naive(payload.recorded_at),
        source=payload.source,
    )
    if all(
        value is None
        for value in (
            reading.temperature,
            reading.humidity,
            reading.rainfall,
            reading.soil_ph,
            reading.soil_moisture,
        )
    ):
        raise HTTPException(status_code=400, detail="At least one reading is required.")
    try:
        db.add(reading)
        db.commit()
        db.refresh(reading)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not save the environment reading.")
    return _environment_out(reading)


@router.get("/{farm_id}/history")
def farm_history(
    farm_id: int,
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    farm = get_owned_farm(db, farm_id, current_user.id)
    environment, observations, predictions, harvests, feedback = _load_farm_data(db, farm_id)
    return {
        "farm": _farm_out(farm),
        "counts": {
            "observations": len(observations),
            "environment_readings": len(environment),
            "predictions": len(predictions),
            "harvests": len(harvests),
            "feedback": len(feedback),
        },
        "observations": [_observation_out(item) for item in observations[:limit]],
        "environment": [_environment_out(item) for item in environment[:limit]],
        "predictions": [_prediction_out(item) for item in predictions[:limit]],
        "harvests": [_harvest_out(item) for item in harvests[:limit]],
        "feedback": [_feedback_out(item) for item in feedback[:limit]],
    }


@router.get("/{farm_id}/insights")
def farm_insights(farm_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    farm = get_owned_farm(db, farm_id, current_user.id)
    environment, observations, predictions, harvests, feedback = _load_farm_data(db, farm_id)
    return build_insights(farm, environment, observations, predictions, harvests, feedback)


@router.get("/{farm_id}/environment-trends")
def environment_trends(
    farm_id: int,
    weeks: int = Query(8, ge=1, le=52),
    months: int = Query(6, ge=1, le=24),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_farm(db, farm_id, current_user.id)
    environment, _, _, _, _ = _load_farm_data(db, farm_id)
    return {
        "weekly": weekly_environment_trends(environment, weeks),
        "monthly": monthly_environment_trends(environment, months),
        "latest": _environment_out(environment[0]) if environment else None,
    }


@router.get("/{farm_id}/disease-history")
def farm_disease_history(farm_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    get_owned_farm(db, farm_id, current_user.id)
    _, _, predictions, _, feedback = _load_farm_data(db, farm_id)
    analysis = disease_history(predictions)
    analysis["evaluation"] = evaluate_disease(predictions, feedback)
    return analysis


@router.get("/{farm_id}/yield-history")
def farm_yield_history(farm_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    get_owned_farm(db, farm_id, current_user.id)
    _, _, predictions, harvests, _ = _load_farm_data(db, farm_id)
    return yield_history(predictions, harvests)


@router.post("/{farm_id}/harvest", status_code=status.HTTP_201_CREATED)
def create_harvest(
    farm_id: int,
    payload: HarvestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_farm(db, farm_id, current_user.id)
    harvest = ActualHarvest(
        farm_id=farm_id,
        harvest_quantity=payload.harvest_quantity,
        harvest_unit=payload.harvest_unit,
        harvest_scope=payload.harvest_scope,
        harvest_date=_naive(payload.harvest_date),
        farmer_notes=payload.farmer_notes,
    )
    try:
        db.add(harvest)
        db.commit()
        db.refresh(harvest)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not save the harvest record.")
    return _harvest_out(harvest)


@router.post("/{farm_id}/feedback", status_code=status.HTTP_201_CREATED)
def create_feedback(
    farm_id: int,
    payload: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    get_owned_farm(db, farm_id, current_user.id)
    if payload.feedback_type == "correction" and not payload.corrected_result:
        raise HTTPException(status_code=400, detail="A corrected result is required for a correction.")

    if payload.prediction_id is not None:
        prediction = (
            db.query(PredictionRecord)
            .filter(
                PredictionRecord.id == payload.prediction_id,
                PredictionRecord.farm_id == farm_id,
                PredictionRecord.user_id == current_user.id,
            )
            .first()
        )
        if prediction is None:
            raise HTTPException(status_code=404, detail="Prediction not found for this farm.")

    feedback = FarmerFeedback(
        farm_id=farm_id,
        prediction_id=payload.prediction_id,
        feedback_type=payload.feedback_type,
        farmer_comment=payload.farmer_comment,
        corrected_result=payload.corrected_result,
        verification_status="pending",
    )
    try:
        db.add(feedback)
        db.commit()
        db.refresh(feedback)
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not save the feedback.")
    return _feedback_out(feedback)
