"""Guards that the FastAPI app imports and every feature router is wired up.

Importing backend.main would have failed immediately if a router was referenced
without being imported (the kind of mistake that takes the whole API down and
silently breaks account creation). Keeping this as a discovered test means a
broken import fails the test suite instead of a live demo.
"""

import unittest

from backend.main import app


class AppWiringTests(unittest.TestCase):
    def setUp(self):
        self.paths = set(app.openapi()["paths"].keys())

    def test_auth_routes_registered(self):
        self.assertIn("/api/auth/register", self.paths)
        self.assertIn("/api/auth/login", self.paths)
        self.assertIn("/api/auth/me", self.paths)

    def test_feature_routers_registered(self):
        expected = [
            "/api/disease/predict",
            "/api/yield/predict",
            "/api/datasets/summary",
        ]
        for path in expected:
            self.assertIn(path, self.paths)


if __name__ == "__main__":
    unittest.main()
