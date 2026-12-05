"""Reliability metrics computed only from verified ground truth or farmer harvest records."""

import json
from datetime import datetime
from typing import Iterable

import numpy as np
from sklearn.metrics import confusion_matrix, mean_absolute_error, mean_squared_error, precision_recall_fscore_support


CLASS_LABELS = ("healthy", "multiple", "rust")
UNIT_TO_KG = {"kg": 1.0, "g": 0.001, "tonne": 1000.0}
MATCH_WINDOW_DAYS = 14


def _details(row):
    if not row.details:
        return {}
    try:
        value = json.loads(row.details)
        return value if isinstance(value, dict) else {}
    except (TypeError, ValueError):
        return {}


def _datetime(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None) if value.tzinfo else value
    try:
        parsed = datetime.fromisoformat(str(value))
        return parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
    except ValueError:
        return None


def _predicted_value(prediction, scope):
    details = _details(prediction)
    if scope == "per_plant_month":
        value = details.get("predicted_value_monthly")
        if value is None:
            weekly = details.get("predicted_value_weekly")
            value = float(weekly) * 4.3 if weekly is not None else None
    else:
        value = details.get("predicted_value_weekly")
    if value is None:
        value = prediction.predicted_result
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _actual_kg(harvest):
    factor = UNIT_TO_KG.get((harvest.harvest_unit or "").lower())
    if factor is None or harvest.harvest_quantity is None:
        return None
    try:
        return float(harvest.harvest_quantity) * factor
    except (TypeError, ValueError):
        return None


def pair_predictions_with_harvests(predictions, harvests, window_days=MATCH_WINDOW_DAYS):
    yield_predictions = [
        prediction
        for prediction in predictions
        if prediction.prediction_type == "yield" and _datetime(prediction.prediction_date)
    ]
    sorted_harvests = sorted(
        [harvest for harvest in harvests if _datetime(harvest.harvest_date)],
        key=lambda harvest: _datetime(harvest.harvest_date),
    )
    used_prediction_ids = set()
    comparisons = []

    for harvest in sorted_harvests:
        harvest_date = _datetime(harvest.harvest_date)
        scope = harvest.harvest_scope or "per_plant_week"
        candidates = []
        for prediction in yield_predictions:
            if prediction.id in used_prediction_ids:
                continue
            prediction_date = _datetime(prediction.prediction_date)
            gap = abs((prediction_date - harvest_date).total_seconds()) / 86400.0
            if gap <= window_days:
                candidates.append((gap, prediction))
        if not candidates:
            continue

        _, prediction = min(candidates, key=lambda item: item[0])
        used_prediction_ids.add(prediction.id)
        predicted = _predicted_value(prediction, scope)
        actual = _actual_kg(harvest)
        comparable = scope != "farm_total" and predicted is not None and actual is not None
        error = predicted - actual if comparable else None
        comparisons.append(
            {
                "harvest_id": harvest.id,
                "prediction_id": prediction.id,
                "harvest_date": harvest_date.isoformat(),
                "prediction_date": _datetime(prediction.prediction_date).isoformat(),
                "scope": scope,
                "predicted": round(predicted, 3) if predicted is not None else None,
                "actual": round(actual, 3) if actual is not None else None,
                "unit": "kg",
                "comparable": comparable,
                "error": round(error, 3) if error is not None else None,
                "absolute_error": round(abs(error), 3) if error is not None else None,
                "comparison_note": None
                if comparable
                else "Harvest scope or units do not match the prediction; no error was calculated.",
            }
        )
    return comparisons


def evaluate_yield(predictions, harvests, window_days=MATCH_WINDOW_DAYS):
    comparisons = pair_predictions_with_harvests(predictions, harvests, window_days)
    usable = [item for item in comparisons if item["comparable"]]
    if len(usable) < 2:
        return {
            "available": False,
            "reason": "At least two comparable harvest records are needed for yield metrics.",
            "sample_count": len(usable),
            "comparisons": comparisons,
        }

    predicted = np.array([item["predicted"] for item in usable], dtype=float)
    actual = np.array([item["actual"] for item in usable], dtype=float)
    errors = predicted - actual
    return {
        "available": True,
        "sample_count": len(usable),
        "mae": round(float(mean_absolute_error(actual, predicted)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(actual, predicted))), 4),
        "mean_error": round(float(errors.mean()), 4),
        "unit": "kg",
        "basis": "farmer-reported harvest records paired with stored predictions",
        "comparisons": comparisons,
    }


def evaluate_disease(predictions, feedback):
    prediction_map = {
        prediction.id: prediction
        for prediction in predictions
        if prediction.prediction_type == "disease" and prediction.predicted_result
    }
    verified = [
        item
        for item in feedback
        if item.verification_status == "verified"
        and item.prediction_id in prediction_map
    ]
    pairs = []
    for item in verified:
        predicted = prediction_map[item.prediction_id].predicted_result
        actual = (item.corrected_result or predicted or "").strip().lower()
        if actual in CLASS_LABELS and predicted in CLASS_LABELS:
            pairs.append((actual, predicted))

    if not pairs:
        return {
            "available": False,
            "reason": "No verified ground-truth disease feedback is available.",
            "sample_count": 0,
        }

    y_true, y_pred = zip(*pairs)
    labels = list(CLASS_LABELS)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )
    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    return {
        "available": True,
        "sample_count": len(pairs),
        "labels": labels,
        "per_class": {
            label: {
                "precision": round(float(precision[index]), 4),
                "recall": round(float(recall[index]), 4),
                "f1": round(float(f1[index]), 4),
                "support": int((np.array(y_true) == label).sum()),
            }
            for index, label in enumerate(labels)
        },
        "macro": {
            "precision": round(float(np.mean(precision)), 4),
            "recall": round(float(np.mean(recall)), 4),
            "f1": round(float(np.mean(f1)), 4),
        },
        "confusion_matrix": {
            "labels": labels,
            "rows_actual": [
                [int(value) for value in row] for row in matrix.tolist()
            ],
        },
        "basis": "verified farmer feedback only; confidence scores are not used as correctness",
    }
