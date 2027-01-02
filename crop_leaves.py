"""
crop_leaves.py
Splits a photo containing several jasmine leaves into one image per leaf, so
each leaf can be labelled and added to the real-image training pool separately.

Examples:
    python crop_leaves.py --source "data/realdata/inbox/photo.jpg" --label multiple --dry-run
    python crop_leaves.py --source "data/realdata/inbox" --label healthy
    python crop_leaves.py --source "data/realdata/inbox/photo.jpg" --label rust \
        --boxes boxes.json --preview-dir data/realdata/preview
    python crop_leaves.py --source "data/realdata/photo1.jpeg" --auto-label --dry-run
"""

import argparse
import csv
import importlib
import json
import os

import cv2
import numpy as np

CLASSES = ("healthy", "multiple", "rust")
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
DEFAULT_SOURCE = os.path.join("data", "realdata", "inbox")
DEFAULT_TARGET_DIR = os.path.join("data", "realdata")
DEFAULT_MIN_AREA = 0.01
DEFAULT_PADDING = 0.05
DEFAULT_MODEL_PATH = os.path.join("models", "jasmine_disease_model.h5")
MODEL_IMAGE_SIZE = (224, 224)


def _safe_name(value):
    return "".join(character if character.isalnum() else "_" for character in value).strip("_") or "leaf"


def _image_paths(source):
    if os.path.isfile(source):
        if source.lower().endswith(IMAGE_EXTENSIONS):
            return [source]
        return []
    if os.path.isdir(source):
        return sorted(
            os.path.join(source, name)
            for name in os.listdir(source)
            if name.lower().endswith(IMAGE_EXTENSIONS)
        )
    raise FileNotFoundError(f"Source not found: {source}")


def _load_boxes(path):
    if not path:
        return {}
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("Boxes file must be a JSON object mapping filenames to box lists.")
    return data


def find_leaf_boxes(image, min_area_fraction=DEFAULT_MIN_AREA, padding=DEFAULT_PADDING):
    height, width = image.shape[:2]
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([25, 40, 30]), np.array([95, 255, 255]))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = min_area_fraction * height * width
    boxes = []
    for contour in contours:
        if cv2.contourArea(contour) < min_area:
            continue
        x, y, box_width, box_height = cv2.boundingRect(contour)
        margin = int(max(box_width, box_height) * padding)
        x1 = max(0, x - margin)
        y1 = max(0, y - margin)
        x2 = min(width, x + box_width + margin)
        y2 = min(height, y + box_height + margin)
        boxes.append((x1, y1, x2, y2))
    return sorted(boxes, key=lambda box: (box[1], box[0]))


def _load_disease_model(model_path=DEFAULT_MODEL_PATH):
    from tensorflow.keras.models import load_model 

    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Disease model not found: {model_path}")
    return load_model(model_path, compile=False)


def predict_leaf_label(model, crop):
    """Return (label, confidence) for a single BGR leaf crop."""
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    array = cv2.resize(rgb, MODEL_IMAGE_SIZE).astype("float32") / 255.0
    scores = model.predict(np.expand_dims(array, axis=0), verbose=0)[0]
    index = int(np.argmax(scores))
    return CLASSES[index], float(scores[index])


def crop_leaves(source, label, target_dir=DEFAULT_TARGET_DIR, min_area_fraction=DEFAULT_MIN_AREA,
                padding=DEFAULT_PADDING, dry_run=False, boxes=None, preview_dir=None,
                auto_label=False, model_path=DEFAULT_MODEL_PATH, model=None):
    if not auto_label and label not in CLASSES:
        raise ValueError(f"Label must be one of {CLASSES}, got: {label}")
    if auto_label and model is None:
        model = _load_disease_model(model_path)

    paths = _image_paths(source)
    if not paths:
        raise FileNotFoundError(f"No images found in: {source}")

    rows = []
    label_counts = {class_name: 0 for class_name in CLASSES}
    for path in paths:
        image = cv2.imread(path)
        if image is None:
            print(f"Skipping unreadable image: {path}")
            continue
        height, width = image.shape[:2]
        filename = os.path.basename(path)
        override = boxes.get(filename) if boxes else None
        if override:
            selected = [tuple(int(value) for value in box) for box in override]
            detection = "manual"
        else:
            selected = find_leaf_boxes(image, min_area_fraction, padding)
            detection = "auto"
        if not selected:
            print(f"No leaves detected in: {path}")
            continue

        stem = _safe_name(os.path.splitext(filename)[0])
        if preview_dir:
            os.makedirs(preview_dir, exist_ok=True)
            annotated = image.copy()
            for index, (x1, y1, x2, y2) in enumerate(selected, start=1):
                cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 3)
                cv2.putText(annotated, str(index), (x1 + 5, y1 + 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imwrite(os.path.join(preview_dir, f"{stem}_boxes.jpg"), annotated)

        for index, (x1, y1, x2, y2) in enumerate(selected, start=1):
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(width, x2)
            y2 = min(height, y2)
            crop = image[y1:y2, x1:x2]
            target_label = label
            confidence = None
            if auto_label:
                target_label, confidence = predict_leaf_label(model, crop)
            label_counts[target_label] += 1
            name = f"{stem}_leaf{index:02d}.jpg"
            destination = os.path.join(target_dir, target_label, name)
            rows.append({
                "source_file": path.replace("\\", "/"),
                "label": target_label,
                "confidence": "" if confidence is None else f"{confidence:.4f}",
                "detection": detection,
                "box": f"{x1},{y1},{x2},{y2}",
                "target_file": os.path.join(target_label, name).replace("\\", "/"),
            })
            if dry_run:
                suffix = "" if confidence is None else f" {target_label} ({confidence:.2f})"
                print(f"[dry-run] {name}: box={rows[-1]['box']}{suffix}")
                continue
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            if not cv2.imwrite(destination, crop, [int(cv2.IMWRITE_JPEG_QUALITY), 95]):
                raise IOError(f"Could not write crop: {destination}")

    if dry_run:
        print(f"Dry run: {len(rows)} leaf crops from {len(paths)} image(s).")
        return {"dry_run": True, "crops": len(rows), "rows": rows}

    manifest_path = os.path.join(target_dir, "crop_manifest.csv")
    os.makedirs(target_dir, exist_ok=True)
    with open(manifest_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["source_file", "label", "confidence", "detection", "box", "target_file"],
        )
        writer.writeheader()
        writer.writerows(rows)

    if auto_label:
        summary = ", ".join(f"{name}={count}" for name, count in label_counts.items())
        print(f"Saved {len(rows)} auto-labelled leaf crops ({summary}) to {target_dir}")
    else:
        print(f"Saved {len(rows)} leaf crops to {os.path.join(target_dir, label)}")
    print(f"Manifest: {manifest_path}")
    print("Next step: python split_dataset.py")
    return {
        "target_dir": target_dir,
        "label": label,
        "auto_label": auto_label,
        "label_counts": label_counts,
        "crops": len(rows),
        "manifest": manifest_path,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=DEFAULT_SOURCE, help="Image file or folder of images.")
    parser.add_argument("--label", choices=CLASSES,
                        help="Label for every detected leaf. Required unless --auto-label is used.")
    parser.add_argument("--target-dir", default=DEFAULT_TARGET_DIR)
    parser.add_argument("--min-area", type=float, default=DEFAULT_MIN_AREA,
                        help="Minimum leaf area as a fraction of the photo area.")
    parser.add_argument("--padding", type=float, default=DEFAULT_PADDING,
                        help="Extra margin around each detected leaf, as a fraction of its size.")
    parser.add_argument("--dry-run", action="store_true", help="Show detections without writing files.")
    parser.add_argument("--boxes", default=None,
                        help="JSON file of manual boxes: {\"photo.jpg\": [[x1,y1,x2,y2], ...]}.")
    parser.add_argument("--preview-dir", default=None,
                        help="Folder for annotated images showing the detected boxes.")
    parser.add_argument("--auto-label", action="store_true",
                        help="Label each leaf with the disease model instead of --label.")
    parser.add_argument("--model", default=DEFAULT_MODEL_PATH,
                        help="Disease model used by --auto-label.")
    args = parser.parse_args()

    if not args.auto_label and not args.label:
        parser.error("--label is required unless --auto-label is used")

    result = crop_leaves(
        args.source,
        args.label,
        args.target_dir,
        args.min_area,
        args.padding,
        args.dry_run,
        _load_boxes(args.boxes),
        args.preview_dir,
        args.auto_label,
        args.model,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
