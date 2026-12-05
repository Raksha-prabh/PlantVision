"""
build_leaf_reference.py
Regenerates the leaf-embedding reference file used by the open-set validity gate.

Run after retraining the disease model:
    python build_leaf_reference.py
"""

import tensorflow as tf

from backend.model_loader_patch import apply_keras_patches
from backend.leaf_validator import REFERENCE_PATH, build_reference

apply_keras_patches()

model = tf.keras.models.load_model("models/jasmine_disease_model.h5")
matrix = build_reference(model)
print(f"Saved {matrix.shape[0]} reference embeddings to {REFERENCE_PATH}")
