import io
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import split_dataset
from backend.auth import router as auth_router
from backend.database import Base, get_db
import backend.live_dataset as live_dataset
from backend.live_dataset import router as dataset_router, save_leaf_capture
from backend.models_db import (
    ActualHarvest,
    FarmerFeedback,
    Farm,
    LiveLeafCapture,
    PredictionRecord,
    User,
)
from import_public_dataset import import_public_dataset

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(auth_router)
app.include_router(dataset_router)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


class LiveDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        engine.dispose()

    def setUp(self):
        with TestingSessionLocal() as db:
            for model in (
                LiveLeafCapture,
                FarmerFeedback,
                ActualHarvest,
                PredictionRecord,
                Farm,
                User,
            ):
                db.query(model).delete()
            db.commit()
        self.alice = self.register("Alice Grower", "alice@example.com")
        self.bob = self.register("Bob Grower", "bob@example.com")

    def tearDown(self):
        app.dependency_overrides[get_db] = override_get_db

    def register(self, name, email):
        response = self.client.post(
            "/api/auth/register",
            json={
                "full_name": name,
                "phone_or_email": email,
                "password": "Pass123",
            },
        )
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def headers(self, auth):
        return {"Authorization": f"Bearer {auth['access_token']}"}

    def user_id(self, auth):
        response = self.client.get("/api/auth/me", headers=self.headers(auth))
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["id"]

    def create_farm(self, auth, name="Test Farm"):
        with TestingSessionLocal() as db:
            farm = Farm(user_id=self.user_id(auth), farm_name=name)
            db.add(farm)
            db.commit()
            db.refresh(farm)
            return farm.id

    def sample_image_bytes(self):
        buffer = io.BytesIO()
        Image.new("RGB", (32, 32), (40, 120, 60)).save(buffer, format="JPEG")
        return buffer.getvalue()

    def test_leaf_capture_label_and_export(self):
        farm_id = self.create_farm(self.alice)
        with tempfile.TemporaryDirectory(dir=live_dataset.ROOT_DIR) as temp_dir:
            captures_dir = os.path.join(temp_dir, "captures")
            curated_dir = os.path.join(temp_dir, "curated")
            captures_rel = os.path.relpath(captures_dir, live_dataset.ROOT_DIR)
            curated_rel = os.path.relpath(curated_dir, live_dataset.ROOT_DIR)
            with patch("backend.live_dataset.LIVE_LEAF_DIR", captures_rel), patch(
                "backend.live_dataset.CURATED_LEAF_DIR", curated_rel
            ):
                with TestingSessionLocal() as db:
                    capture = save_leaf_capture(
                        db,
                        user_id=self.user_id(self.alice),
                        farm_id=farm_id,
                        prediction_id=None,
                        image_bytes=self.sample_image_bytes(),
                        predicted_label="rust",
                        confidence=0.91,
                        source="camera",
                        model_version="test-v1",
                    )
                    capture_id = capture.id

                listed = self.client.get(
                    "/api/datasets/leaf-captures", headers=self.headers(self.alice)
                )
                self.assertEqual(listed.status_code, 200, listed.text)
                self.assertEqual(len(listed.json()), 1)
                self.assertEqual(listed.json()[0]["predicted_label"], "rust")

                image = self.client.get(
                    f"/api/datasets/leaf-captures/{capture_id}/image",
                    headers=self.headers(self.alice),
                )
                self.assertEqual(image.status_code, 200, image.text)
                self.assertTrue(image.headers["content-type"].startswith("image/jpeg"))

                forbidden = self.client.post(
                    f"/api/datasets/leaf-captures/{capture_id}/label",
                    headers=self.headers(self.bob),
                    json={"verified_label": "healthy", "verification_status": "verified"},
                )
                self.assertEqual(forbidden.status_code, 404, forbidden.text)

                labelled = self.client.post(
                    f"/api/datasets/leaf-captures/{capture_id}/label",
                    headers=self.headers(self.alice),
                    json={"verified_label": "multiple", "verification_status": "verified"},
                )
                self.assertEqual(labelled.status_code, 200, labelled.text)
                self.assertEqual(labelled.json()["verified_label"], "multiple")

                prepared = self.client.post(
                    "/api/datasets/leaf/prepare", headers=self.headers(self.alice)
                )
                self.assertEqual(prepared.status_code, 200, prepared.text)
                self.assertEqual(prepared.json()["total"], 1)
                self.assertTrue(
                    os.path.isfile(
                        os.path.join(curated_dir, "multiple", f"live_{capture_id}.jpg")
                    )
                )

    def test_live_yield_rows_from_prediction_and_harvest(self):
        farm_id = self.create_farm(self.alice)
        with TestingSessionLocal() as db:
            prediction = PredictionRecord(
                user_id=self.user_id(self.alice),
                farm_id=farm_id,
                kind="yield",
                summary="0.4 kg/plant/week",
                prediction_type="yield",
                predicted_result="0.4",
                prediction_date=datetime.utcnow() - timedelta(days=1),
                details=json.dumps(
                    {
                        "disease": "healthy",
                        "inputs_used": {
                            "disease": "healthy",
                            "disease_confidence": 0.93,
                            "temperature_c": 26.5,
                            "humidity_percent": 62.0,
                            "rainfall_mm": 3.0,
                            "soil_ph": 6.7,
                            "soil_moisture_percent": 52.0,
                        },
                    }
                ),
            )
            harvest = ActualHarvest(
                farm_id=farm_id,
                harvest_quantity=2.15,
                harvest_unit="kg",
                harvest_scope="per_plant_week",
                harvest_date=datetime.utcnow(),
            )
            db.add_all([prediction, harvest])
            db.commit()

        preview = self.client.get(
            "/api/datasets/yield/preview", headers=self.headers(self.alice)
        )
        self.assertEqual(preview.status_code, 200, preview.text)
        body = preview.json()
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["rows"][0]["yield_kg_per_plant_per_week"], 2.15)
        self.assertEqual(body["rows"][0]["disease"], "healthy")

        other = self.client.get(
            "/api/datasets/yield/preview", headers=self.headers(self.bob)
        )
        self.assertEqual(other.json()["count"], 0)

        exported = self.client.get(
            "/api/datasets/yield/export", headers=self.headers(self.alice)
        )
        self.assertEqual(exported.status_code, 200, exported.text)
        self.assertEqual(exported.headers["X-Row-Count"], "1")
        self.assertIn("live_harvest", exported.text)

    def test_public_dataset_import_and_split(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = os.path.join(temp_dir, "public_source")
            target = os.path.join(temp_dir, "public_imports")
            destination = os.path.join(temp_dir, "split")
            for label in ("Healthy", "Rust"):
                os.makedirs(os.path.join(source, label), exist_ok=True)
                for index in range(5):
                    with open(
                        os.path.join(source, label, f"{label.lower()}_{index}.jpg"), "wb"
                    ) as handle:
                        handle.write(b"not a real image")

            result = import_public_dataset(
                source,
                target,
                class_map=json.dumps({"Healthy": "healthy", "Rust": "rust"}),
            )
            self.assertEqual(result["total"], 10)
            self.assertEqual(result["counts"], {"healthy": 5, "rust": 5})
            self.assertTrue(os.path.isfile(os.path.join(target, "import_manifest.csv")))

            with patch.object(
                split_dataset,
                "SOURCE_DIRS",
                ((os.path.join(target), "public_"),),
            ), patch.object(split_dataset, "DEST_DIR", destination):
                split_dataset.split_dataset()

            healthy_train = os.path.join(destination, "train", "healthy")
            self.assertTrue(any(os.path.isfile(os.path.join(healthy_train, name)) for name in os.listdir(healthy_train)))


if __name__ == "__main__":
    unittest.main()
