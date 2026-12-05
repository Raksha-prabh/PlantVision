import json
import unittest
from datetime import datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth import router as auth_router
from backend.database import Base, get_db
from backend.farm_memory import record_prediction, router as farm_router
from backend.farm_schema import ensure_farm_memory_schema
from backend.models_db import (
    ActualHarvest,
    EnvironmentHistory,
    FarmerFeedback,
    Farm,
    FarmObservation,
    PredictionRecord,
    User,
)


CLEAR_ORDER = (
    FarmerFeedback,
    ActualHarvest,
    PredictionRecord,
    FarmObservation,
    EnvironmentHistory,
    Farm,
    User,
)


class FarmMemoryApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.Session = sessionmaker(bind=cls.engine, autocommit=False, autoflush=False)
        Base.metadata.create_all(bind=cls.engine)

        cls.app = FastAPI()
        cls.app.include_router(auth_router)
        cls.app.include_router(farm_router)

        def override_get_db():
            db = cls.Session()
            try:
                yield db
            finally:
                db.close()

        cls.app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(cls.app)

    @classmethod
    def tearDownClass(cls):
        cls.engine.dispose()

    def setUp(self):
        with self.Session() as db:
            for model in CLEAR_ORDER:
                db.query(model).delete()
            db.commit()

    def register(self, email):
        response = self.client.post(
            "/api/auth/register",
            json={
                "full_name": "Test Farmer",
                "phone_or_email": email,
                "password": "secret123",
            },
        )
        self.assertEqual(response.status_code, 201, response.text)
        data = response.json()
        return data["access_token"], data["user"]["id"]

    def auth(self, token):
        return {"Authorization": f"Bearer {token}"}

    def test_expected_tables_exist(self):
        names = set(inspect(self.engine).get_table_names())
        for table in ("farms", "farm_observations", "environment_history", "prediction_records", "actual_harvests", "farmer_feedback"):
            self.assertIn(table, names)

    def test_legacy_prediction_table_is_upgraded(self):
        engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TABLE prediction_records ("
                    "id INTEGER PRIMARY KEY, "
                    "user_id INTEGER NOT NULL, "
                    "kind VARCHAR(20) NOT NULL, "
                    "summary VARCHAR(255) NOT NULL, "
                    "details TEXT, "
                    "created_at DATETIME)"
                )
            )
        ensure_farm_memory_schema(bind=engine)
        columns = {column["name"] for column in inspect(engine).get_columns("prediction_records")}
        for column in ("farm_id", "prediction_type", "predicted_result", "confidence_score", "model_version", "prediction_date"):
            self.assertIn(column, columns)
        engine.dispose()

    def test_farm_endpoints_and_farmer_isolation(self):
        token_a, user_a = self.register("farmer-a@example.com")
        token_b, user_b = self.register("farmer-b@example.com")
        headers_a = self.auth(token_a)
        headers_b = self.auth(token_b)

        farm_a = self.client.post("/api/farms/", headers=headers_a, json={"farm_name": "Jasmine A", "farm_size": 2.5}).json()
        farm_b = self.client.post("/api/farms/", headers=headers_a, json={"farm_name": "Jasmine B"}).json()
        self.assertEqual(farm_a["user_id"], user_a)

        self.client.post(
            f"/api/farms/{farm_a['id']}/observations",
            headers=headers_a,
            json={"observation_type": "irrigation", "observation_value": "20 minutes"},
        )
        self.client.post(
            f"/api/farms/{farm_a['id']}/environment",
            headers=headers_a,
            json={"temperature": 28, "humidity": 72, "soil_moisture": 48},
        )
        self.client.post(
            f"/api/farms/{farm_a['id']}/harvest",
            headers=headers_a,
            json={"harvest_quantity": 0.3, "harvest_unit": "kg", "harvest_scope": "per_plant_week"},
        )

        with self.Session() as db:
            record = record_prediction(
                db,
                user_id=user_a,
                farm_id=farm_a["id"],
                prediction_type="disease",
                predicted_result="rust",
                confidence_score=0.91,
                model_version="test-v1",
            )
            prediction_id = record.id

        history = self.client.get(f"/api/farms/{farm_a['id']}/history", headers=headers_a).json()
        self.assertEqual(history["counts"]["observations"], 1)
        self.assertEqual(history["counts"]["environment_readings"], 1)
        self.assertEqual(history["counts"]["predictions"], 1)
        self.assertEqual(history["counts"]["harvests"], 1)

        forbidden = self.client.get(f"/api/farms/{farm_a['id']}/history", headers=headers_b)
        self.assertEqual(forbidden.status_code, 404)

        list_b = self.client.get("/api/farms/", headers=headers_b).json()
        self.assertEqual([farm["id"] for farm in list_b["farms"]], [])
        self.assertNotEqual(user_a, user_b)
        self.assertNotEqual(farm_a["id"], farm_b["id"])

        feedback = self.client.post(
            f"/api/farms/{farm_b['id']}/feedback",
            headers=headers_b,
            json={"prediction_id": prediction_id, "feedback_type": "disagree", "corrected_result": "healthy"},
        )
        self.assertEqual(feedback.status_code, 404)

    def test_missing_and_invalid_inputs(self):
        unauthenticated = self.client.post("/api/farms/", json={"farm_name": "No auth"})
        self.assertEqual(unauthenticated.status_code, 401)

        token, _ = self.register("invalid@example.com")
        headers = self.auth(token)
        invalid_farm = self.client.post("/api/farms/", headers=headers, json={"farm_name": "Bad", "farm_size": -1})
        self.assertEqual(invalid_farm.status_code, 422)

        farm = self.client.post("/api/farms/", headers=headers, json={"farm_name": "Valid Farm"}).json()
        empty_environment = self.client.post(
            f"/api/farms/{farm['id']}/environment", headers=headers, json={}
        )
        self.assertEqual(empty_environment.status_code, 400)

        invalid_source = self.client.post(
            f"/api/farms/{farm['id']}/observations",
            headers=headers,
            json={"observation_type": "note", "source": "unknown"},
        )
        self.assertEqual(invalid_source.status_code, 422)

        missing_correction = self.client.post(
            f"/api/farms/{farm['id']}/feedback",
            headers=headers,
            json={"feedback_type": "correction"},
        )
        self.assertEqual(missing_correction.status_code, 400)

    def test_full_name_rejects_numbers(self):
        invalid_register = self.client.post(
            "/api/auth/register",
            json={
                "full_name": "Ravi 123",
                "phone_or_email": "name-numbers@example.com",
                "password": "secret123",
            },
        )
        self.assertEqual(invalid_register.status_code, 422, invalid_register.text)
        self.assertIn("numbers", invalid_register.text)

        invalid_login = self.client.post(
            "/api/auth/login",
            json={
                "phone_or_email": "name-numbers@example.com",
                "password": "secret123",
                "full_name": "Ravi 123",
            },
        )
        self.assertEqual(invalid_login.status_code, 422, invalid_login.text)

        valid_register = self.client.post(
            "/api/auth/register",
            json={
                "full_name": "Ravi Kumar",
                "phone_or_email": "name-valid@example.com",
                "password": "secret123",
            },
        )
        self.assertEqual(valid_register.status_code, 201, valid_register.text)

    def test_historical_analysis_with_synthetic_data(self):
        token, user_id = self.register("analysis@example.com")
        headers = self.auth(token)
        farm = self.client.post("/api/farms/", headers=headers, json={"farm_name": "Analysis Farm"}).json()
        farm_id = farm["id"]
        today = datetime(2026, 1, 20, 12, 0, 0)

        with self.Session() as db:
            for offset in range(-70, -44, 4):
                db.add(
                    EnvironmentHistory(
                        farm_id=farm_id,
                        temperature=26,
                        humidity=58,
                        rainfall=1,
                        soil_ph=6.4,
                        soil_moisture=45,
                        recorded_at=today + timedelta(days=offset),
                        source="sensor",
                    )
                )
            for offset in range(-5, 1):
                disease_day = offset in (-5, -3, -1)
                db.add(
                    EnvironmentHistory(
                        farm_id=farm_id,
                        temperature=27,
                        humidity=85 if disease_day else 55,
                        rainfall=6 if disease_day else 0,
                        soil_ph=6.5,
                        soil_moisture=60,
                        recorded_at=today + timedelta(days=offset),
                        source="sensor",
                    )
                )

            disease_ids = []
            for offset, result in ((-5, "rust"), (-3, "multiple"), (-1, "rust"), (-4, "healthy"), (-2, "healthy"), (0, "healthy")):
                prediction = PredictionRecord(
                    user_id=user_id,
                    farm_id=farm_id,
                    kind="disease",
                    summary=result,
                    prediction_type="disease",
                    predicted_result=result,
                    confidence_score=0.8,
                    model_version="test-disease-v1",
                    prediction_date=today + timedelta(days=offset),
                )
                db.add(prediction)
                db.flush()
                disease_ids.append((prediction.id, result))

            for offset, value in ((-6, 0.40), (-3, 0.42)):
                db.add(
                    PredictionRecord(
                        user_id=user_id,
                        farm_id=farm_id,
                        kind="yield",
                        summary=str(value),
                        prediction_type="yield",
                        predicted_result=str(value),
                        model_version="test-yield-v1",
                        prediction_date=today + timedelta(days=offset),
                        details=json.dumps({"predicted_value_weekly": value, "predicted_value_monthly": round(value * 4.3, 3)}),
                    )
                )
            for offset, value in ((-5, 0.30), (-2, 0.31)):
                db.add(
                    ActualHarvest(
                        farm_id=farm_id,
                        harvest_quantity=value,
                        harvest_unit="kg",
                        harvest_scope="per_plant_week",
                        harvest_date=today + timedelta(days=offset),
                        farmer_notes="Synthetic test record",
                    )
                )

            first_prediction_id, first_result = disease_ids[0]
            db.add(
                FarmerFeedback(
                    farm_id=farm_id,
                    prediction_id=first_prediction_id,
                    feedback_type="correction",
                    corrected_result=first_result,
                    verification_status="verified",
                )
            )
            db.commit()

        insights = self.client.get(f"/api/farms/{farm_id}/insights", headers=headers)
        self.assertEqual(insights.status_code, 200)
        data = insights.json()
        self.assertTrue(data["sufficient_data"])
        codes = {item["code"] for item in data["insights"]}
        self.assertIn("disease_frequency", codes)
        self.assertIn("soil_moisture_change", codes)
        self.assertIn("harvest_prediction_gap", codes)
        self.assertIn("verified_disease_feedback", codes)
        self.assertTrue(data["analysis"]["correlations"]["available"])
        self.assertTrue(data["analysis"]["yield_history"]["evaluation"]["available"])

        correlations = data["analysis"]["correlations"]["correlations"]
        humidity = next(item for item in correlations if item["variable"] == "humidity")
        self.assertGreater(humidity["correlation"], 0.3)
        self.assertIn("does not show", data["analysis"]["correlations"]["caveat"])

        disease = self.client.get(f"/api/farms/{farm_id}/disease-history", headers=headers).json()
        self.assertTrue(disease["evaluation"]["available"])
        self.assertEqual(disease["evaluation"]["sample_count"], 1)

        yields = self.client.get(f"/api/farms/{farm_id}/yield-history", headers=headers).json()
        self.assertEqual(yields["evaluation"]["sample_count"], 2)
        self.assertGreater(yields["evaluation"]["mae"], 0)


if __name__ == "__main__":
    unittest.main()
