"""Guards against the failures that broke farm creation and image detection.

- The default database must stay local, so the app works without XAMPP/MySQL.
- Auth dependencies must not turn a DB outage into a 500 on /api/disease/predict.
- Real-world leaf photos must still pass the open-set gate.
"""

import os
import unittest

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from backend.auth import create_access_token, get_current_user, get_optional_user
from backend.database import DB_PATH, DEFAULT_DATABASE_URL


class BrokenSession:
    def query(self, *args, **kwargs):
        raise SQLAlchemyError("simulated database outage")


class LocalDatabaseTests(unittest.TestCase):
    def test_default_database_is_local_sqlite(self):
        self.assertTrue(DEFAULT_DATABASE_URL.startswith("sqlite:///"))
        self.assertTrue(os.path.isabs(DB_PATH))
        self.assertEqual(os.path.basename(DB_PATH), "plantvision.db")


class AuthDependencyTests(unittest.TestCase):
    def setUp(self):
        self.token = create_access_token({"sub": "1"})
        self.db = BrokenSession()

    def test_optional_user_degrades_to_anonymous_on_db_error(self):
        self.assertIsNone(get_optional_user(token=self.token, db=self.db))

    def test_current_user_reports_db_error_as_503(self):
        with self.assertRaises(HTTPException) as caught:
            get_current_user(token=self.token, db=self.db)
        self.assertEqual(caught.exception.status_code, 503)


class RealLeafGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from backend import leaf_validator
        from backend.model_loader_patch import apply_keras_patches

        apply_keras_patches()
        import tensorflow as tf

        cls.leaf_validator = leaf_validator
        cls.model = tf.keras.models.load_model(
            os.path.join("models", "jasmine_disease_model.h5")
        )
        leaf_validator.ensure_reference(cls.model)

    def test_real_world_leaf_photo_is_accepted(self):
        path = os.path.join(
            "data", "live", "leaf_captures", "20",
            "388ba59c2a4c4ee58f4e3364306fcc50.jpg",
        )
        if not os.path.exists(path):
            self.skipTest("Real-world leaf sample not available.")

        from PIL import Image

        from backend.main import preprocess_image

        result = self.leaf_validator.validate_leaf(
            self.model, preprocess_image(Image.open(path).convert("RGB"))
        )
        self.assertTrue(result["is_leaf"], result)


if __name__ == "__main__":
    unittest.main()
