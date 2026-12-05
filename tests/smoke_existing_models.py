import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database import Base, get_db
from backend.main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = Session()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

with TestClient(app) as client:
    registered = client.post(
        "/api/auth/register",
        json={
            "full_name": "Smoke Farmer",
            "phone_or_email": "smoke-farmer@example.com",
            "password": "secret123",
        },
    )
    assert registered.status_code == 201, registered.text
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    farm = client.post("/api/farms/", headers=headers, json={"farm_name": "Smoke Farm"})
    assert farm.status_code == 201, farm.text
    farm_id = farm.json()["id"]

    image_paths = glob.glob("data/split/test/healthy/*.jpg")
    assert image_paths, "No test leaf image found."
    with open(image_paths[0], "rb") as image_file:
        image_bytes = image_file.read()
    disease = client.post(
        "/api/disease/predict",
        headers=headers,
        data={"farm_id": str(farm_id)},
        files={"file": ("leaf.jpg", image_bytes, "image/jpeg")},
    )
    assert disease.status_code == 200, disease.text
    disease_data = disease.json()
    assert disease_data["disease"] in ("healthy", "multiple", "rust")
    assert disease_data["farm_record_id"]

    yield_result = client.post(
        "/api/yield/predict",
        headers=headers,
        json={
            "disease": disease_data["disease"],
            "disease_confidence": disease_data["confidence"],
            "temperature_c": 27,
            "humidity_percent": 60,
            "rainfall_mm": 3,
            "soil_ph": 6.5,
            "soil_moisture_percent": 50,
            "farm_id": farm_id,
        },
    )
    assert yield_result.status_code == 200, yield_result.text
    assert yield_result.json()["farm_record_id"]

    history = client.get(f"/api/farms/{farm_id}/history", headers=headers)
    assert history.status_code == 200, history.text
    kinds = {item["prediction_type"] for item in history.json()["predictions"]}
    assert kinds == {"disease", "yield"}

print("EXISTING_MODEL_SMOKE_OK")
