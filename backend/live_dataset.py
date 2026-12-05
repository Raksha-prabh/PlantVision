import csv
import io
import json
import os
import shutil
import uuid
from collections import Counter
from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session
from PIL import Image

from backend.auth import get_current_user
from backend.database import get_db
from backend.evaluation import CLASS_LABELS, pair_predictions_with_harvests
from backend.farm_memory import get_owned_farm
from backend.models_db import ActualHarvest, Farm, LiveLeafCapture, PredictionRecord, User

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVE_LEAF_DIR = os.path.join("data", "live", "leaf_captures")
CURATED_LEAF_DIR = os.path.join("data", "live", "curated_leaves")
PUBLIC_LEAF_DIR = os.path.join("data", "public_imports")
BASE_LEAF_DIR = os.path.join("data", "night_jasmine", "data_Shiuly_Night_jasmine")
LIVE_YIELD_CSV = os.path.join("data", "live_yield_dataset.csv")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
MONTHLY_WEEKS = 4.3
YIELD_FEATURES = [
    "disease",
    "disease_confidence",
    "temperature_c",
    "humidity_percent",
    "rainfall_mm",
    "soil_ph",
    "soil_moisture_percent",
]
YIELD_TARGET = "yield_kg_per_plant_per_week"

router = APIRouter()


def _absolute(relative_path):
    return os.path.join(ROOT_DIR, relative_path)


def _safe_absolute(relative_path):
    absolute = os.path.realpath(_absolute(relative_path))
    root = os.path.realpath(ROOT_DIR)
    try:
        if os.path.commonpath([root, absolute]) != root:
            return None
    except ValueError:
        return None
    return absolute


def _iso(value):
    if value is None:
        return None
    return value.isoformat()


def _details(row):
    if not row.details:
        return {}
    try:
        value = json.loads(row.details)
        return value if isinstance(value, dict) else {}
    except (TypeError, ValueError):
        return {}


def _count_images(directory):
    absolute = _absolute(directory)
    if not os.path.isdir(absolute):
        return 0
    total = 0
    for label in CLASS_LABELS:
        class_dir = os.path.join(absolute, label)
        if os.path.isdir(class_dir):
            total += sum(
                1
                for name in os.listdir(class_dir)
                if name.lower().endswith(IMAGE_EXTENSIONS)
            )
    return total


def save_leaf_capture(
    db: Session,
    user_id: int,
    farm_id: Optional[int],
    prediction_id: Optional[int],
    image_bytes: bytes,
    predicted_label: str,
    confidence: Optional[float],
    source: str,
    model_version: Optional[str],
):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    relative_dir = os.path.join(LIVE_LEAF_DIR, str(user_id))
    os.makedirs(_absolute(relative_dir), exist_ok=True)
    relative_path = os.path.join(relative_dir, f"{uuid.uuid4().hex}.jpg").replace("\\", "/")
    image.save(_absolute(relative_path), "JPEG", quality=90, optimize=True)

    capture = LiveLeafCapture(
        user_id=user_id,
        farm_id=farm_id,
        prediction_id=prediction_id,
        image_path=relative_path,
        predicted_label=predicted_label,
        confidence=round(float(confidence), 4) if confidence is not None else None,
        verification_status="pending",
        source=source if source in {"camera", "upload", "public_import"} else "upload",
        model_version=model_version,
    )
    db.add(capture)
    db.commit()
    db.refresh(capture)
    return capture


def _features_from_details(row):
    details = _details(row)
    source = details.get("inputs_used") if isinstance(details.get("inputs_used"), dict) else details
    disease = str(source.get("disease") or "").strip().lower()
    if disease not in CLASS_LABELS:
        return None

    features = {"disease": disease}
    for key in YIELD_FEATURES[1:]:
        value = source.get(key)
        if value is None:
            return None
        try:
            features[key] = float(value)
        except (TypeError, ValueError):
            return None
    if not 0 <= features["disease_confidence"] <= 1:
        return None
    return features


def build_live_yield_rows(db: Session, user_id: int, farm_id: Optional[int] = None):
    query = (
        db.query(PredictionRecord)
        .join(Farm, Farm.id == PredictionRecord.farm_id)
        .filter(Farm.user_id == user_id, PredictionRecord.prediction_type == "yield")
    )
    if farm_id is not None:
        query = query.filter(PredictionRecord.farm_id == farm_id)
    predictions = query.order_by(PredictionRecord.prediction_date.asc()).all()
    if not predictions:
        return []

    farm_ids = sorted({prediction.farm_id for prediction in predictions if prediction.farm_id})
    if not farm_ids:
        return []
    harvests = db.query(ActualHarvest).filter(ActualHarvest.farm_id.in_(farm_ids)).all()
    comparisons = {
        item["prediction_id"]: item
        for item in pair_predictions_with_harvests(predictions, harvests)
        if item["comparable"]
    }

    rows = []
    for prediction in predictions:
        comparison = comparisons.get(prediction.id)
        if comparison is None:
            continue
        features = _features_from_details(prediction)
        if features is None:
            continue
        actual_kg = float(comparison["actual"])
        if comparison["scope"] == "per_plant_month":
            actual_kg /= MONTHLY_WEEKS
        if actual_kg <= 0:
            continue
        recorded_at = prediction.prediction_date or prediction.created_at
        rows.append(
            {
                **features,
                YIELD_TARGET: round(actual_kg, 3),
                "source": "live_harvest",
                "farm_id": prediction.farm_id,
                "prediction_id": prediction.id,
                "harvest_id": comparison["harvest_id"],
                "harvest_scope": comparison["scope"],
                "recorded_at": _iso(recorded_at),
            }
        )
    return rows


def write_live_yield_csv(rows, path=LIVE_YIELD_CSV):
    absolute = _absolute(path)
    os.makedirs(os.path.dirname(absolute), exist_ok=True)
    fieldnames = YIELD_FEATURES + [
        YIELD_TARGET,
        "source",
        "farm_id",
        "prediction_id",
        "harvest_id",
        "harvest_scope",
        "recorded_at",
    ]
    with open(absolute, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key) for key in fieldnames})
    return path


def prepare_leaf_export(db: Session, user_id: int):
    captures = (
        db.query(LiveLeafCapture)
        .filter(
            LiveLeafCapture.user_id == user_id,
            LiveLeafCapture.verification_status == "verified",
            LiveLeafCapture.verified_label.in_(CLASS_LABELS),
        )
        .order_by(LiveLeafCapture.id.asc())
        .all()
    )
    counts = Counter()
    for capture in captures:
        source = _safe_absolute(capture.image_path)
        if source is None or not os.path.isfile(source):
            continue
        target_dir = _absolute(os.path.join(CURATED_LEAF_DIR, capture.verified_label))
        os.makedirs(target_dir, exist_ok=True)
        target = os.path.join(target_dir, f"live_{capture.id}.jpg")
        shutil.copy2(source, target)
        counts[capture.verified_label] += 1
    return dict(counts)


def serialize_capture(capture):
    return {
        "id": capture.id,
        "farm_id": capture.farm_id,
        "predicted_label": capture.predicted_label,
        "confidence": capture.confidence,
        "verified_label": capture.verified_label,
        "verification_status": capture.verification_status,
        "source": capture.source,
        "captured_at": _iso(capture.captured_at),
        "reviewed_at": _iso(capture.reviewed_at),
        "image_url": f"/api/datasets/leaf-captures/{capture.id}/image",
    }


def _owned_capture(db: Session, capture_id: int, user_id: int):
    capture = (
        db.query(LiveLeafCapture)
        .filter(LiveLeafCapture.id == capture_id, LiveLeafCapture.user_id == user_id)
        .first()
    )
    if capture is None:
        raise HTTPException(status_code=404, detail="Leaf capture not found.")
    return capture


class LabelInput(BaseModel):
    verified_label: Optional[Literal["healthy", "multiple", "rust"]] = None
    verification_status: Literal["verified", "rejected"] = "verified"


@router.get("/api/datasets/summary")
def dataset_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    leaf_total = (
        db.query(func.count(LiveLeafCapture.id))
        .filter(LiveLeafCapture.user_id == current_user.id)
        .scalar()
        or 0
    )
    leaf_verified = (
        db.query(func.count(LiveLeafCapture.id))
        .filter(
            LiveLeafCapture.user_id == current_user.id,
            LiveLeafCapture.verification_status == "verified",
        )
        .scalar()
        or 0
    )
    leaf_pending = (
        db.query(func.count(LiveLeafCapture.id))
        .filter(
            LiveLeafCapture.user_id == current_user.id,
            LiveLeafCapture.verification_status == "pending",
        )
        .scalar()
        or 0
    )
    yield_rows = len(build_live_yield_rows(db, current_user.id))
    return {
        "leaf_captures": {
            "total": leaf_total,
            "verified": leaf_verified,
            "pending": leaf_pending,
        },
        "live_yield_rows": yield_rows,
        "images": {
            "base_public_dataset": _count_images(BASE_LEAF_DIR),
            "public_imports": _count_images(PUBLIC_LEAF_DIR),
            "curated_live": _count_images(CURATED_LEAF_DIR),
        },
        "paths": {
            "live_captures": LIVE_LEAF_DIR,
            "curated_live": CURATED_LEAF_DIR,
            "public_imports": PUBLIC_LEAF_DIR,
            "live_yield_csv": LIVE_YIELD_CSV,
        },
    }


@router.get("/api/datasets/leaf-captures")
def list_leaf_captures(
    farm_id: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if farm_id is not None:
        get_owned_farm(db, farm_id, current_user.id)
    query = db.query(LiveLeafCapture).filter(LiveLeafCapture.user_id == current_user.id)
    if farm_id is not None:
        query = query.filter(LiveLeafCapture.farm_id == farm_id)
    captures = (
        query.order_by(LiveLeafCapture.id.desc())
        .limit(limit)
        .all()
    )
    return [serialize_capture(capture) for capture in captures]


@router.get("/api/datasets/leaf-captures/{capture_id}/image")
def leaf_capture_image(
    capture_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    capture = _owned_capture(db, capture_id, current_user.id)
    absolute = _safe_absolute(capture.image_path)
    if absolute is None or not os.path.isfile(absolute):
        raise HTTPException(status_code=404, detail="Capture image is missing.")
    return FileResponse(absolute, media_type="image/jpeg")


@router.post("/api/datasets/leaf-captures/{capture_id}/label")
def label_leaf_capture(
    capture_id: int,
    payload: LabelInput,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    capture = _owned_capture(db, capture_id, current_user.id)
    if payload.verification_status == "verified" and payload.verified_label is None:
        raise HTTPException(status_code=400, detail="Choose the confirmed disease label.")
    capture.verified_label = payload.verified_label
    capture.verification_status = payload.verification_status
    capture.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(capture)
    return serialize_capture(capture)


@router.post("/api/datasets/leaf/prepare")
def prepare_leaf_dataset(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    counts = prepare_leaf_export(db, current_user.id)
    return {
        "counts": counts,
        "total": sum(counts.values()),
        "directory": CURATED_LEAF_DIR,
        "next_step": "python split_dataset.py && python train_disease_model.py",
    }


@router.get("/api/datasets/yield/preview")
def preview_live_yield(
    farm_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if farm_id is not None:
        get_owned_farm(db, farm_id, current_user.id)
    rows = build_live_yield_rows(db, current_user.id, farm_id)
    return {"count": len(rows), "rows": rows[:200]}


@router.get("/api/datasets/yield/export")
def export_live_yield(
    farm_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if farm_id is not None:
        get_owned_farm(db, farm_id, current_user.id)
    rows = build_live_yield_rows(db, current_user.id, farm_id)
    path = write_live_yield_csv(rows)
    with open(_absolute(path), "rb") as handle:
        content = handle.read()
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="live_yield_dataset.csv"',
            "X-Row-Count": str(len(rows)),
        },
    )


__all__ = [
    "router",
    "save_leaf_capture",
    "build_live_yield_rows",
    "write_live_yield_csv",
    "prepare_leaf_export",
    "YIELD_FEATURES",
    "YIELD_TARGET",
]
