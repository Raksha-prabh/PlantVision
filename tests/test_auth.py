"""Account creation and login tests.

These use an in-memory SQLite database so they never depend on MySQL/XAMPP
being up. Run them before every demo to confirm that creating an account
works end to end.
"""

import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.auth import router as auth_router
from backend.database import Base, get_db
from backend.models_db import User


def build_app():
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

    app = FastAPI()
    app.include_router(auth_router)
    app.dependency_overrides[get_db] = override_get_db
    return app, Session


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        app, self.Session = build_app()
        self.client = TestClient(app)

    def _payload(self, **overrides):
        data = {
            "full_name": "Asha Rao",
            "phone_or_email": "asha@example.com",
            "password": "secret123",
        }
        data.update(overrides)
        return data

    def test_register_creates_account(self):
        response = self.client.post("/api/auth/register", json=self._payload())
        self.assertEqual(response.status_code, 201, response.text)

        body = response.json()
        self.assertTrue(body["access_token"])
        self.assertEqual(body["user"]["full_name"], "Asha Rao")
        self.assertEqual(body["user"]["phone_or_email"], "asha@example.com")

        db = self.Session()
        try:
            self.assertEqual(db.query(User).count(), 1)
        finally:
            db.close()

    def test_duplicate_account_is_rejected(self):
        self.client.post("/api/auth/register", json=self._payload())
        response = self.client.post("/api/auth/register", json=self._payload())
        self.assertEqual(response.status_code, 400, response.text)

    def test_short_password_is_rejected(self):
        response = self.client.post(
            "/api/auth/register", json=self._payload(password="123")
        )
        self.assertEqual(response.status_code, 422, response.text)

    def test_name_with_numbers_is_rejected(self):
        response = self.client.post(
            "/api/auth/register", json=self._payload(full_name="Asha 2")
        )
        self.assertEqual(response.status_code, 422, response.text)

    def test_login_after_registration(self):
        self.client.post("/api/auth/register", json=self._payload())
        response = self.client.post(
            "/api/auth/login",
            json={"phone_or_email": "asha@example.com", "password": "secret123"},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(response.json()["access_token"])

    def test_login_wrong_password_is_rejected(self):
        self.client.post("/api/auth/register", json=self._payload())
        response = self.client.post(
            "/api/auth/login",
            json={"phone_or_email": "asha@example.com", "password": "wrongpass"},
        )
        self.assertEqual(response.status_code, 401, response.text)


if __name__ == "__main__":
    unittest.main()
