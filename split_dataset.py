"""
split_dataset.py
Splits data/night_jasmine/data_Shiuly_Night_jasmine/<class>/*.jpg
into data/split/train, data/split/val, data/split/test
in an 80 / 10 / 10 ratio, preserving class subfolders.

Run this ONCE from your project root:
    python split_dataset.py
"""

import os
import random
import shutil

# ---- CONFIG ----
SOURCE_DIR = os.path.join("data", "night_jasmine", "data_Shiuly_Night_jasmine")
DEST_DIR = os.path.join("data", "split")
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
TEST_RATIO = 0.1
SEED = 42
# -----------------

random.seed(SEED)

def split_dataset():
    if not os.path.isdir(SOURCE_DIR):
        raise FileNotFoundError(f"Source folder not found: {SOURCE_DIR}")

    classes = [d for d in os.listdir(SOURCE_DIR) if os.path.isdir(os.path.join(SOURCE_DIR, d))]
    print(f"Found classes: {classes}")

    for split in ["train", "val", "test"]:
        for cls in classes:
            os.makedirs(os.path.join(DEST_DIR, split, cls), exist_ok=True)

    for cls in classes:
        cls_path = os.path.join(SOURCE_DIR, cls)
        images = [f for f in os.listdir(cls_path) if f.lower().endswith((".jpg", ".jpeg", ".png"))]
        random.shuffle(images)

        n_total = len(images)
        n_train = int(n_total * TRAIN_RATIO)
        n_val = int(n_total * VAL_RATIO)

        train_files = images[:n_train]
        val_files = images[n_train:n_train + n_val]
        test_files = images[n_train + n_val:]

        for fname in train_files:
            shutil.copy2(os.path.join(cls_path, fname), os.path.join(DEST_DIR, "train", cls, fname))
        for fname in val_files:
            shutil.copy2(os.path.join(cls_path, fname), os.path.join(DEST_DIR, "val", cls, fname))
        for fname in test_files:
            shutil.copy2(os.path.join(cls_path, fname), os.path.join(DEST_DIR, "test", cls, fname))

        print(f"[{cls}] total={n_total} -> train={len(train_files)}, val={len(val_files)}, test={len(test_files)}")

    print("\nDone. Split dataset created at:", DEST_DIR)


if __name__ == "__main__":
    split_dataset()
