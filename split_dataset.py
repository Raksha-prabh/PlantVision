"""
split_dataset.py
Splits jasmine leaf images into data/split/{train,val,test} in an 80/10/10
ratio. It combines the original public Kaggle dataset, imported public images,
verified live captures collected through the app, and manually labelled real
photos placed in data/realdata/{healthy,multiple,rust}.

Run from the project root:
    python split_dataset.py
"""

import os
import random
import shutil

BASE_SOURCE_DIR = os.path.join("data", "night_jasmine", "data_Shiuly_Night_jasmine")
LIVE_SOURCE_DIR = os.path.join("data", "live", "curated_leaves")
PUBLIC_SOURCE_DIR = os.path.join("data", "public_imports")
REAL_SOURCE_DIR = os.path.join("data", "realdata")
DEST_DIR = os.path.join("data", "split")
SOURCE_DIRS = (
    (BASE_SOURCE_DIR, ""),
    (LIVE_SOURCE_DIR, "live_"),
    (PUBLIC_SOURCE_DIR, "public_"),
    (REAL_SOURCE_DIR, "real_"),
)
CLASSES = ("healthy", "multiple", "rust")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
SEED = 42

random.seed(SEED)


def _images_from(source_dir, class_name, prefix):
    class_dir = os.path.join(source_dir, class_name)
    if not os.path.isdir(class_dir):
        return []
    return [
        (prefix + name, os.path.join(class_dir, name))
        for name in os.listdir(class_dir)
        if name.lower().endswith(IMAGE_EXTENSIONS)
    ]


def split_dataset():
    active_sources = [
        (source_dir, prefix)
        for source_dir, prefix in SOURCE_DIRS
        if os.path.isdir(source_dir)
    ]
    if not active_sources:
        raise FileNotFoundError(f"No source folder found. Expected one of: {SOURCE_DIRS}")

    print("Sources:", ", ".join(source for source, _ in active_sources))

    for split in ("train", "val", "test"):
        for cls in CLASSES:
            class_dir = os.path.join(DEST_DIR, split, cls)
            os.makedirs(class_dir, exist_ok=True)
            for name in os.listdir(class_dir):
                path = os.path.join(class_dir, name)
                if os.path.isfile(path):
                    os.remove(path)

    for cls in CLASSES:
        images = []
        used_names = set()
        for source_dir, prefix in active_sources:
            for original_name, source_path in _images_from(source_dir, cls, prefix):
                name = original_name
                suffix = 1
                while name in used_names:
                    name = f"{prefix}{suffix}_{original_name}"
                    suffix += 1
                used_names.add(name)
                images.append((name, source_path))

        random.shuffle(images)
        n_total = len(images)
        n_train = int(n_total * TRAIN_RATIO)
        n_val = int(n_total * VAL_RATIO)
        train_files = images[:n_train]
        val_files = images[n_train:n_train + n_val]
        test_files = images[n_train + n_val:]

        for split, files in (("train", train_files), ("val", val_files), ("test", test_files)):
            for name, source_path in files:
                shutil.copy2(source_path, os.path.join(DEST_DIR, split, cls, name))

        print(
            f"[{cls}] total={n_total} -> "
            f"train={len(train_files)}, val={len(val_files)}, test={len(test_files)}"
        )

    print("\nDone. Split dataset created at:", DEST_DIR)


if __name__ == "__main__":
    split_dataset()
