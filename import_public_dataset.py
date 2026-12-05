"""
import_public_dataset.py
Copies a public leaf-dataset folder into PlantVision's image pool. Source class
folders must be mapped to the model's three labels: healthy, multiple, rust.

Examples:
    python import_public_dataset.py --source-dir "path/to/data_Shiuly_Night_jasmine" \
        --map '{"healthy":"healthy","multiple":"multiple","rust":"rust"}'

    python import_public_dataset.py --source-dir "path/to/AJLCD-2025/images" \
        --map '{"Healthy":"healthy"}' --limit-per-class 500
"""

import argparse
import csv
import json
import os
import shutil
from collections import Counter

CLASSES = ("healthy", "multiple", "rust")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
DEFAULT_TARGET_DIR = os.path.join("data", "public_imports")


def _normalise(value):
    return str(value).strip().lower().replace(" ", "_")


def _load_class_map(raw):
    if not raw:
        return {}
    if os.path.isfile(raw):
        with open(raw, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    else:
        data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Class mapping must be a JSON object.")
    return {_normalise(key): _normalise(value) for key, value in data.items()}


def _safe_name(value):
    return "".join(character if character.isalnum() else "_" for character in value).strip("_") or "dataset"


def import_public_dataset(
    source_dir,
    target_dir=DEFAULT_TARGET_DIR,
    class_map=None,
    limit_per_class=None,
    prefix="public",
):
    if not os.path.isdir(source_dir):
        raise FileNotFoundError(f"Source folder not found: {source_dir}")

    mapping = _load_class_map(class_map)
    dataset_name = _safe_name(os.path.basename(os.path.normpath(source_dir)))
    counts = Counter()
    manifest_rows = []

    for source_class in sorted(os.listdir(source_dir)):
        class_dir = os.path.join(source_dir, source_class)
        if not os.path.isdir(class_dir):
            continue
        label = mapping.get(_normalise(source_class))
        if label is None:
            print(f"Skipping unmapped class folder: {source_class}")
            continue
        if label not in CLASSES:
            print(f"Skipping unsupported mapped label '{label}' for {source_class}.")
            continue

        target_class_dir = os.path.join(target_dir, label)
        os.makedirs(target_class_dir, exist_ok=True)
        names = sorted(
            name for name in os.listdir(class_dir)
            if name.lower().endswith(IMAGE_EXTENSIONS)
        )
        if limit_per_class is not None:
            names = names[:limit_per_class]

        for name in names:
            destination_name = f"{prefix}_{dataset_name}_{counts[label] + 1}_{name}"
            destination = os.path.join(target_class_dir, destination_name)
            shutil.copy2(os.path.join(class_dir, name), destination)
            manifest_rows.append(
                {
                    "source_dataset": dataset_name,
                    "source_class": source_class,
                    "source_file": os.path.join(source_class, name).replace("\\", "/"),
                    "label": label,
                    "target_file": os.path.join(label, destination_name).replace("\\", "/"),
                }
            )
            counts[label] += 1

    os.makedirs(target_dir, exist_ok=True)
    manifest_path = os.path.join(target_dir, "import_manifest.csv")
    with open(manifest_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "source_dataset",
                "source_class",
                "source_file",
                "label",
                "target_file",
            ],
        )
        writer.writeheader()
        writer.writerows(manifest_rows)

    return {
        "source_dir": source_dir,
        "target_dir": target_dir,
        "counts": dict(counts),
        "total": sum(counts.values()),
        "manifest": manifest_path,
        "next_step": "python split_dataset.py && python train_disease_model.py",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--target-dir", default=DEFAULT_TARGET_DIR)
    parser.add_argument("--map", dest="class_map", default=None)
    parser.add_argument("--limit-per-class", type=int, default=None)
    args = parser.parse_args()

    result = import_public_dataset(
        args.source_dir,
        args.target_dir,
        args.class_map,
        args.limit_per_class,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
