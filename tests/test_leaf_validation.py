"""Regression test for the open-set leaf gate.

The disease model is a 3-class softmax, so it will confidently label a random
image as "rust". These tests make sure the embedding-similarity gate still
rejects non-leaf images and still accepts real leaves, so a confident-but-wrong
prediction can never reach the treatment advice again.
"""

import glob
import os
import unittest

import numpy as np
from PIL import Image

from backend import leaf_validator

MODEL_PATH = os.path.join("models", "jasmine_disease_model.h5")
REFERENCE_PATH = leaf_validator.REFERENCE_PATH
LEAF_GLOB = os.path.join("data", "split", "test", "**", "*.jpg")


@unittest.skipUnless(
    os.path.exists(MODEL_PATH) and os.path.exists(REFERENCE_PATH),
    "Disease model or leaf reference embeddings not available.",
)
class LeafGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from backend.model_loader_patch import apply_keras_patches

        apply_keras_patches()
        import tensorflow as tf

        cls.model = tf.keras.models.load_model(MODEL_PATH)
        leaf_validator.ensure_reference(cls.model)

    def _is_leaf(self, image):
        from backend.main import preprocess_image

        result = leaf_validator.validate_leaf(self.model, preprocess_image(image))
        self.assertTrue(result["available"])
        return result["is_leaf"]

    def test_real_leaf_is_accepted(self):
        paths = glob.glob(LEAF_GLOB, recursive=True)
        if not paths:
            self.skipTest("No test leaf images found.")
        image = Image.open(paths[0]).convert("RGB")
        self.assertTrue(self._is_leaf(image))

    def test_noise_is_rejected(self):
        rng = np.random.default_rng(0)
        image = Image.fromarray((rng.random((256, 256, 3)) * 255).astype("uint8"))
        self.assertFalse(self._is_leaf(image))

    def test_solid_colour_is_rejected(self):
        image = Image.new("RGB", (256, 256), (120, 120, 120))
        self.assertFalse(self._is_leaf(image))


if __name__ == "__main__":
    unittest.main()
