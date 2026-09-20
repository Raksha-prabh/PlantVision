"""
backend/main.py
FastAPI backend for JasmineVision.

Run from your project root:
    uvicorn backend.main:app --reload

Then open http://127.0.0.1:8000/docs to test the API interactively.
"""

import io
import os
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.weather_soil import router as weather_soil_router
from backend.yield_predictor import router as yield_router, load_yield_model

from PIL import Image
import tensorflow as tf

# ---- CONFIG ----
MODEL_PATH = os.path.join("models", "jasmine_disease_model.h5")
IMG_SIZE = (224, 224)

# IMPORTANT: this order must match the class_indices printed during training.
# Training printed something like: {'healthy': 0, 'multiple': 1, 'rust': 2}
CLASS_NAMES = ["healthy", "multiple", "rust"]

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

app = FastAPI(title="JasmineVision API", version="1.0.0")
app.include_router(weather_soil_router)
app.include_router(yield_router)
# Allow the React dev server to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    load_yield_model()


@app.get("/")
def root():
    return {"message": "JasmineVision API is running", "model_loaded": model is not None}


def preprocess(image_bytes: bytes) -> np.ndarray:
    """Convert raw upload bytes into the array shape the model expects."""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.array(img) / 255.0              # same rescale used in training
    arr = np.expand_dims(arr, axis=0)        # add batch dimension -> (1, 224, 224, 3)
    return arr


@app.post("/api/disease/predict")
async def predict_disease(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded on server.")

    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Uploaded file must be an image.")

    image_bytes = await file.read()

    try:
        arr = preprocess(image_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read the image file.")

    preds = model.predict(arr)[0]            # shape: (num_classes,)
    idx = int(np.argmax(preds))
    disease = CLASS_NAMES[idx]
    confidence = float(preds[idx])

    return {
        "disease": disease,
        "confidence": round(confidence, 4),
        "all_scores": {
            CLASS_NAMES[i]: round(float(preds[i]), 4) for i in range(len(CLASS_NAMES))
        },
        "recommendation": RECOMMENDATIONS.get(disease, {
            "status": "Unknown",
            "advice": "No recommendation available for this class.",
            "fertilizer": "Consult a local agricultural officer.",
        }),
    }
