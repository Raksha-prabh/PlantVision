"""
backend/main.py
FastAPI backend for PlantVision.

Run from your project root:
    uvicorn backend.main:app --reload

Then open http://127.0.0.1:8000/docs to test the API interactively.
"""

import io
import os
from typing import Literal, Optional
import cv2
import numpy as np
from fastapi import FastAPI, File, Form, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.weather_soil import router as weather_soil_router
from backend.yield_predictor import router as yield_router, load_yield_model
from backend.database import get_db
from backend.models_db import User
from backend.auth import router as auth_router, get_optional_user
from backend.chatbot import router as chatbot_router
from backend.speech import router as speech_router
from backend.farm_memory import router as farm_memory_router, get_owned_farm, record_prediction
from backend.live_dataset import router as dataset_router
from backend.farm_schema import ensure_farm_memory_schema
from backend.explainability import explain_prediction
from backend.leaf_validator import validate_leaf, ensure_reference
from crop_leaves import find_leaf_boxes

from PIL import Image
import tensorflow as tf

# ---- CONFIG ----
MODEL_PATH = os.path.join("models", "jasmine_disease_model.h5")
IMG_SIZE = (224, 224)

# IMPORTANT: this order must match the class_indices printed during training.
# Training printed something like: {'healthy': 0, 'multiple': 1, 'rust': 2}
CLASS_NAMES = ["healthy", "multiple", "rust"]
DISEASE_MODEL_VERSION = "mobilenetv2-h5-v1"
SEVERITY_ORDER = {"healthy": 0, "multiple": 1, "rust": 2}
LEAF_CROP_PADDING = 0.25

# Fertilizer / treatment advice per class.
# Later this moves into a database table managed by the admin dashboard.
RECOMMENDATIONS = {
    "healthy": {
        "status": "Healthy",
        "advice": "No disease detected. Continue regular watering and monitoring.",
        "fertilizer": "Balanced NPK (19:19:19) once every 3-4 weeks.",
    },
    "rust": {
        "status": "Disease Detected",
        "advice": "Rust infection detected. Remove and destroy affected leaves. "
                  "Improve air circulation and avoid overhead watering.",
        "fertilizer": "Copper-based or sulphur-based fungicide spray. "
                      "Follow with balanced NPK after recovery.",
    },
    "multiple": {
        "status": "Disease Detected",
        "advice": "Multiple disease symptoms detected. Isolate affected plants and "
                  "consult a local agricultural officer for confirmation.",
        "fertilizer": "Broad-spectrum fungicide. Avoid nitrogen-heavy fertilizer "
                      "until symptoms subside.",
    },
}
# -----------------

app = FastAPI(title="PlantVision API", version="1.0.0")
# Allow the React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?",
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# The disease model and predictions do not need the database. Start cleanly even
# when MySQL (XAMPP) is not running so demos and image analysis still work.
try:
    ensure_farm_memory_schema()
except Exception as exc:
    print(f"WARNING: Database unavailable ({exc}). Prediction endpoints remain active.")

# Routers — one per feature module
app.include_router(farm_memory_router)
app.include_router(dataset_router)
app.include_router(weather_soil_router)
app.include_router(yield_router)
app.include_router(auth_router)
app.include_router(chatbot_router)
app.include_router(speech_router)
# Load the model once at startup (not per request - that would be very slow)
model = None


@app.on_event("startup")
def load_model():
    global model
    if not os.path.exists(MODEL_PATH):
        print(f"WARNING: Model not found at {MODEL_PATH}. /predict will fail.")
        return
    model = tf.keras.models.load_model(MODEL_PATH)
    print(f"Model loaded from {MODEL_PATH}")
    try:
        ensure_reference(model)
        print("Leaf validity reference embeddings loaded.")
    except Exception as exc:
        print(f"WARNING: Leaf validity reference unavailable ({exc}).")
    load_yield_model()


@app.get("/")
def root():
    return {"message": "PlantVision API is running", "model_loaded": model is not None}


def load_image(image_bytes: bytes) -> Image.Image:
    """Decode an upload into a PIL image in RGB mode."""
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


def preprocess_image(image: Image.Image) -> np.ndarray:
    """Convert a PIL image into the array shape the model expects."""
    arr = np.array(image.convert("RGB").resize(IMG_SIZE)) / 255.0
    return np.expand_dims(arr, axis=0)


def preprocess(image_bytes: bytes) -> np.ndarray:
    """Convert raw upload bytes into the array shape the model expects."""
    return preprocess_image(load_image(image_bytes))


def split_leaf_image(image: Image.Image):
    """Return (box, crop) pairs for each leaf found in an uploaded photo."""
    full_box = [0, 0, image.width, image.height]
    try:
        bgr = cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2BGR)
        boxes = find_leaf_boxes(bgr, padding=LEAF_CROP_PADDING)
    except Exception:
        return [(full_box, image)]
    if len(boxes) <= 1:
        return [(full_box, image)]

    crops = []
    for box in boxes:
        x1, y1, x2, y2 = box
        if x2 - x1 < 32 or y2 - y1 < 32:
            continue
        crops.append(([x1, y1, x2, y2], image.crop((x1, y1, x2, y2))))
    return crops or [(full_box, image)]


def image_to_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=95)
    return buffer.getvalue()


@app.post("/api/disease/predict")
async def predict_disease(
    file: UploadFile = File(...),
    farm_id: Optional[int] = Form(None),
    save_to_dataset: bool = Form(False),
    capture_source: Literal["camera", "upload"] = Form("upload"),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    if farm_id is not None and current_user is None:
        raise HTTPException(status_code=401, detail="Log in to attach a scan to a farm.")
    if farm_id is not None:
        get_owned_farm(db, farm_id, current_user.id)
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded on server.")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    image_bytes = await file.read()

    try:
        original_image = load_image(image_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read the image file.")

    leaf_images = split_leaf_image(original_image)
    evaluated = []
    skipped_leaves = 0
    for box, leaf_image in leaf_images:
        arr = preprocess_image(leaf_image)
        leaf_check = validate_leaf(model, arr)
        if not leaf_check["is_leaf"]:
            skipped_leaves += 1
            continue
        preds = model.predict(arr, verbose=0)[0]
        idx = int(np.argmax(preds))
        evaluated.append({
            "box": box,
            "image": leaf_image,
            "arr": arr,
            "class_index": idx,
            "disease": CLASS_NAMES[idx],
            "confidence": float(preds[idx]),
            "all_scores": {
                CLASS_NAMES[i]: round(float(preds[i]), 4)
                for i in range(len(CLASS_NAMES))
            },
            "leaf_check": leaf_check,
        })

    if not evaluated:
        raise HTTPException(
            status_code=422,
            detail="This does not look like a jasmine leaf. Please take a clear, "
                   "close-up photo of a jasmine leaf and try again.",
        )

    primary = max(
        evaluated,
        key=lambda item: (SEVERITY_ORDER.get(item["disease"], -1), item["confidence"]),
    )
    disease = primary["disease"]
    confidence = primary["confidence"]

    explanation = explain_prediction(
        model, primary["arr"], primary["class_index"], primary["image"]
    )

    result = {
        "disease": disease,
        "confidence": round(confidence, 4),
        "all_scores": primary["all_scores"],
        "recommendation": RECOMMENDATIONS.get(disease, {
            "status": "Unknown",
            "advice": "No recommendation available for this class.",
            "fertilizer": "Consult a local agricultural officer.",
        }),
        "explanation": explanation,
        "leaf_check": primary["leaf_check"],
        "leaf_count": len(leaf_images),
        "analysed_leaves": len(evaluated),
        "skipped_leaves": skipped_leaves,
        "leaf_results": [
            {
                "index": index,
                "box": item["box"],
                "disease": item["disease"],
                "confidence": round(item["confidence"], 4),
                "all_scores": item["all_scores"],
            }
            for index, item in enumerate(evaluated, start=1)
        ],
    }
    if confidence < 0.6:
        result["warning"] = (
            "The leaf is hard to read in this photo. Try a clearer, well-lit image "
            "and confirm any treatment with a local agricultural officer."
        )

    if current_user is not None:
        prediction_record = None
        try:
            prediction_record = record_prediction(
                db,
                user_id=current_user.id,
                farm_id=farm_id,
                prediction_type="disease",
                predicted_result=disease,
                confidence_score=round(confidence, 4),
                model_version=DISEASE_MODEL_VERSION,
                summary=f"{disease} ({round(confidence * 100)}% confidence)",
                details={
                    "disease": disease,
                    "confidence": round(confidence, 4),
                    "all_scores": result["all_scores"],
                    "affected_area_pct": explanation.get("affected_area_pct"),
                    "leaf_count": len(leaf_images),
                    "analysed_leaves": len(evaluated),
                    "leaf_results": [
                        {"disease": item["disease"], "confidence": round(item["confidence"], 4)}
                        for item in evaluated
                    ],
                },
            )
        except Exception:
            db.rollback()
        if prediction_record is not None:
            result["farm_record_id"] = prediction_record.id


    return result

# Apply Keras 3 loading compatibility patches for legacy H5 model
try:
    from backend.model_loader_patch import apply_keras_patches
    apply_keras_patches()
except Exception as e:
    print(f"Failed to apply Keras patches: {e}")
