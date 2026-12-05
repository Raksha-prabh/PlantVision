"""Personal farm history analysis and explanatory, non-causal insights."""

import json
from datetime import datetime

import numpy as np
import pandas as pd

from backend.evaluation import (
    CLASS_LABELS,
    evaluate_disease,
    evaluate_yield,
    pair_predictions_with_harvests,
)


ENVIRONMENT_COLUMNS = ("temperature", "humidity", "rainfall", "soil_ph", "soil_moisture")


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


def _number(value):
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _round(value, digits=3):
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except TypeError:
        return None
    return round(float(value), digits)


def _details(row):
    if not row.details:
        return {}
    try:
        parsed = json.loads(row.details)
        return parsed if isinstance(parsed, dict) else {}
    except (TypeError, ValueError):
        return {}


def _environment_frame(rows):
    records = []
    for row in rows:
        timestamp = _datetime(row.recorded_at)
        if timestamp is None:
            continue
        records.append(
            {
                "id": row.id,
                "recorded_at": timestamp,
                "temperature": _number(row.temperature),
                "humidity": _number(row.humidity),
                "rainfall": _number(row.rainfall),
                "soil_ph": _number(row.soil_ph),
                "soil_moisture": _number(row.soil_moisture),
                "_count": 1.0,
            }
        )
    columns = ["id", "recorded_at", *ENVIRONMENT_COLUMNS, "_count"]
    frame = pd.DataFrame(records, columns=columns)
    if not frame.empty:
        frame["recorded_at"] = pd.to_datetime(frame["recorded_at"])
        frame = frame.sort_values("recorded_at")
    return frame


def _trend(frame, rule, periods, label):
    if frame.empty:
        return {"available": False, "reason": "No environment records yet.", label: []}
    indexed = frame.set_index("recorded_at")
    means = indexed[list(ENVIRONMENT_COLUMNS)].resample(rule).mean().tail(periods)
    counts = indexed["_count"].resample(rule).sum().tail(periods)
    entries = []
    for timestamp, values in means.iterrows():
        entry = {label: timestamp.isoformat(), "observation_count": int(counts.loc[timestamp])}
        for column in ENVIRONMENT_COLUMNS:
            entry[column] = _round(values.get(column))
        entries.append(entry)
    return {"available": bool(entries), label: entries}


def weekly_environment_trends(environment_rows, weeks=8):
    return _trend(_environment_frame(environment_rows), "W", weeks, "week_start")


def monthly_environment_trends(environment_rows, months=6):
    return _trend(_environment_frame(environment_rows), "MS", months, "month_start")


def disease_history(predictions):
    disease_predictions = [
        prediction
        for prediction in predictions
        if prediction.prediction_type == "disease" and prediction.predicted_result
    ]
    counts = {}
    timeline = []
    for prediction in sorted(
        disease_predictions,
        key=lambda item: _datetime(item.prediction_date) or datetime.min,
        reverse=True,
    ):
        disease = str(prediction.predicted_result).lower()
        counts[disease] = counts.get(disease, 0) + 1
        timestamp = _datetime(prediction.prediction_date) or _datetime(prediction.created_at)
        timeline.append(
            {
                "id": prediction.id,
                "disease": disease,
                "confidence": _round(prediction.confidence_score, 4),
                "date": timestamp.isoformat() if timestamp else None,
                "model_version": prediction.model_version,
                "is_disease_observation": disease in CLASS_LABELS and disease != "healthy",
            }
        )
    total = len(disease_predictions)
    frequency = [
        {
            "disease": disease,
            "count": count,
            "share": round(count / total, 4) if total else 0,
        }
        for disease, count in sorted(counts.items(), key=lambda item: item[1], reverse=True)
    ]
    occurrences = sum(
        1 for item in timeline if item["is_disease_observation"]
    )
    return {
        "available": total > 0,
        "total_scans": total,
        "disease_occurrences": occurrences,
        "frequency": frequency,
        "timeline": timeline,
    }


def yield_history(predictions, harvests):
    yield_predictions = [
        prediction
        for prediction in predictions
        if prediction.prediction_type == "yield" and prediction.predicted_result
    ]
    prediction_entries = []
    for prediction in sorted(
        yield_predictions,
        key=lambda item: _datetime(item.prediction_date) or datetime.min,
        reverse=True,
    ):
        details = _details(prediction)
        timestamp = _datetime(prediction.prediction_date) or _datetime(prediction.created_at)
        prediction_entries.append(
            {
                "id": prediction.id,
                "date": timestamp.isoformat() if timestamp else None,
                "weekly": _round(details.get("predicted_value_weekly", prediction.predicted_result)),
                "monthly": _round(details.get("predicted_value_monthly")),
                "model_version": prediction.model_version,
                "unit": "kg per plant",
            }
        )
    harvest_entries = []
    for harvest in sorted(harvests, key=lambda item: _datetime(item.harvest_date) or datetime.min, reverse=True):
        timestamp = _datetime(harvest.harvest_date)
        harvest_entries.append(
            {
                "id": harvest.id,
                "date": timestamp.isoformat() if timestamp else None,
                "quantity": _round(harvest.harvest_quantity),
                "unit": harvest.harvest_unit,
                "scope": harvest.harvest_scope,
                "notes": harvest.farmer_notes,
            }
        )
    return {
        "available": bool(prediction_entries or harvest_entries),
        "predictions": prediction_entries,
        "harvests": harvest_entries,
        "comparisons": pair_predictions_with_harvests(predictions, harvests),
        "evaluation": evaluate_yield(predictions, harvests),
    }


def soil_changes(environment_rows):
    frame = _environment_frame(environment_rows)
    if frame.empty:
        return {
            "available": False,
            "reason": "No soil measurements recorded yet.",
            "recent_count": 0,
            "baseline_count": 0,
            "fields": {},
        }
    latest = frame["recorded_at"].max()
    recent_cutoff = latest - pd.Timedelta(days=30)
    baseline_cutoff = latest - pd.Timedelta(days=90)
    recent = frame[frame["recorded_at"] > recent_cutoff]
    baseline = frame[
        (frame["recorded_at"] >= baseline_cutoff) & (frame["recorded_at"] <= recent_cutoff)
    ]
    fields = {}
    for column in ("soil_ph", "soil_moisture"):
        recent_values = recent.dropna(subset=[column]).sort_values("recorded_at")
        baseline_values = baseline[column].dropna()
        enough = len(recent_values) >= 3 and len(baseline_values) >= 5
        recent_mean = float(recent_values[column].mean()) if len(recent_values) else None
        baseline_mean = float(baseline_values.mean()) if len(baseline_values) else None
        delta = recent_mean - baseline_mean if enough else None
        fields[column] = {
            "recent_mean": _round(recent_mean),
            "baseline_mean": _round(baseline_mean),
            "delta": _round(delta),
            "recent_count": int(len(recent_values)),
            "baseline_count": int(len(baseline_values)),
            "enough_data": enough,
            "recent_record_ids": [int(value) for value in recent_values["id"].tolist()[:8]],
        }
    return {
        "available": any(item["enough_data"] for item in fields.values()),
        "recent_count": int(len(recent)),
        "baseline_count": int(len(baseline)),
        "fields": fields,
    }


def environment_disease_correlations(environment_rows, predictions):
    frame = _environment_frame(environment_rows)
    flags = {}
    for prediction in predictions:
        if prediction.prediction_type != "disease" or not prediction.predicted_result:
            continue
        timestamp = _datetime(prediction.prediction_date) or _datetime(prediction.created_at)
        if timestamp is None:
            continue
        disease = str(prediction.predicted_result).lower()
        flags[timestamp.date()] = int(disease in CLASS_LABELS and disease != "healthy")

    if frame.empty or not flags:
        return {
            "available": False,
            "reason": "Environment readings and disease predictions are both needed.",
            "correlations": [],
        }

    daily = frame.groupby(frame["recorded_at"].dt.date)[list(ENVIRONMENT_COLUMNS)].mean()
    daily = daily.join(pd.Series(flags, name="disease_observed"))
    daily = daily.dropna(subset=["disease_observed"])
    disease_days = int((daily["disease_observed"] == 1).sum())
    comparison_days = int((daily["disease_observed"] == 0).sum())
    if disease_days < 3 or comparison_days < 3:
        return {
            "available": False,
            "reason": "At least three disease days and three non-disease days are needed.",
            "disease_days": disease_days,
            "comparison_days": comparison_days,
            "correlations": [],
        }

    results = []
    for column in ENVIRONMENT_COLUMNS:
        subset = daily[["disease_observed", column]].dropna()
        if len(subset) < 6 or subset["disease_observed"].nunique() < 2:
            continue
        if subset[column].nunique() < 2:
            continue
        coefficient = float(np.corrcoef(subset[column], subset["disease_observed"])[0, 1])
        if not np.isfinite(coefficient):
            continue
        disease_mean = float(subset.loc[subset["disease_observed"] == 1, column].mean())
        comparison_mean = float(subset.loc[subset["disease_observed"] == 0, column].mean())
        results.append(
            {
                "variable": column,
                "correlation": round(coefficient, 3),
                "disease_day_mean": _round(disease_mean),
                "comparison_day_mean": _round(comparison_mean),
                "difference": _round(disease_mean - comparison_mean),
                "sample_days": int(len(subset)),
                "disease_days": disease_days,
                "comparison_days": comparison_days,
                "method": "point-biserial correlation on daily farm averages",
            }
        )
    return {
        "available": bool(results),
        "disease_days": disease_days,
        "comparison_days": comparison_days,
        "correlations": results,
        "caveat": "Correlation does not show that an environmental condition caused a disease.",
    }


def _supports(records, limit=8):
    return records[:limit]


def _insight(code, title, message, basis, observations_used, supports, caveat):
    return {
        "code": code,
        "title": title,
        "message": message,
        "basis": basis,
        "observations_used": observations_used,
        "supporting_records": supports,
        "caveat": caveat,
    }


def build_insights(farm, environment_rows, observations, predictions, harvests, feedback):
    env_frame = _environment_frame(environment_rows)
    disease = disease_history(predictions)
    yields = yield_history(predictions, harvests)
    soil = soil_changes(environment_rows)
    correlations = environment_disease_correlations(environment_rows, predictions)
    disease_evaluation = evaluate_disease(predictions, feedback)
    insights = []
    total_records = len(env_frame) + len(observations) + len(predictions) + len(harvests) + len(feedback)

    if total_records < 5:
        insights.append(
            _insight(
                "insufficient_data",
                "Historical data is still limited",
                "Only a few records are available for this farm. Continue recording observations, "
                "weather, soil readings, predictions, and actual harvests to make personal patterns more useful.",
                "insufficient_data",
                total_records,
                [],
                "No pattern is claimed from sparse data.",
            )
        )
        return {
            "farm": {"id": farm.id, "name": farm.farm_name},
            "total_records": total_records,
            "insights": insights,
            "sufficient_data": False,
            "analysis": {
                "disease_history": disease,
                "yield_history": yields,
                "soil_changes": soil,
                "correlations": correlations,
                "disease_evaluation": disease_evaluation,
            },
        }

    if disease["disease_occurrences"] >= 2:
        top = disease["frequency"][0]
        supports = _supports(
            [
                {"type": "prediction", "id": item["id"], "date": item["date"]}
                for item in disease["timeline"]
                if item["is_disease_observation"]
            ]
        )
        insights.append(
            _insight(
                "disease_frequency",
                "Repeated disease observations",
                f"Your farm recorded '{top['disease']}' in {top['count']} of "
                f"{disease['total_scans']} disease scans. This is a frequency count of stored scans.",
                "observation",
                top["count"],
                supports,
                "A scan is not a laboratory diagnosis; confirm symptoms with a local expert.",
            )
        )

    for item in correlations.get("correlations", []):
        magnitude = abs(item["correlation"])
        difference = abs(item["difference"] or 0)
        if magnitude < 0.35 and difference < 5:
            continue
        direction = "higher" if (item["difference"] or 0) > 0 else "lower"
        label = item["variable"].replace("_", " ")
        supports = _supports(
            [
                {"type": "prediction", "id": entry["id"], "date": entry["date"]}
                for entry in disease["timeline"]
                if entry["is_disease_observation"]
            ]
        )
        insights.append(
            _insight(
                f"correlation_{item['variable']}",
                f"Similar {label} conditions before disease observations",
                f"{label.capitalize()} on disease-observation days was {direction} than on comparison "
                f"days in this farm's records (correlation {item['correlation']:+.2f}).",
                "correlation",
                item["sample_days"],
                supports,
                "This is a correlation from historical records, not proof of cause or a diagnosis.",
            )
        )

    moisture = soil.get("fields", {}).get("soil_moisture", {})
    if moisture.get("enough_data") and abs(moisture.get("delta") or 0) >= 5:
        direction = "higher" if moisture["delta"] > 0 else "lower"
        supports = _supports(
            [{"type": "environment", "id": value} for value in moisture["recent_record_ids"]]
        )
        insights.append(
            _insight(
                "soil_moisture_change",
                "Recent soil moisture differs from your baseline",
                f"Recent soil moisture averaged {moisture['recent_mean']}% versus "
                f"{moisture['baseline_mean']}% in the earlier baseline, about "
                f"{abs(moisture['delta']):.1f} percentage points {direction}.",
                "observation",
                moisture["recent_count"] + moisture["baseline_count"],
                supports,
                "Compare with field conditions before changing irrigation.",
            )
        )

    comparable = [item for item in yields["comparisons"] if item["comparable"]]
    if comparable:
        latest = comparable[-1]
        relation = "lower" if latest["error"] > 0 else "higher"
        insights.append(
            _insight(
                "harvest_prediction_gap",
                "Latest harvest compared with the prediction",
                f"Your actual harvest was {relation} than the stored model prediction for the matched "
                f"period (difference {abs(latest['error']):.3f} kg).",
                "comparison",
                2,
                [
                    {"type": "harvest", "id": latest["harvest_id"], "date": latest["harvest_date"]},
                    {"type": "prediction", "id": latest["prediction_id"], "date": latest["prediction_date"]},
                ],
                "Farmer-reported harvest comparison, not a validated model accuracy percentage.",
            )
        )

    if disease_evaluation.get("available"):
        insights.append(
            _insight(
                "verified_disease_feedback",
                "Verified feedback is available",
                f"Reliability metrics can be calculated from {disease_evaluation['sample_count']} "
                "verified farmer feedback records. No unverified disagreement is used.",
                "verified_metrics",
                disease_evaluation["sample_count"],
                [],
                "Metrics describe only the verified records for this farm.",
            )
        )

    if not insights:
        insights.append(
            _insight(
                "no_repeated_pattern_yet",
                "No repeated pattern yet",
                "Records are available, but no sufficiently supported pattern was found yet. "
                "Keep recording consistent observations to improve personal analysis.",
                "insufficient_data",
                total_records,
                [],
                "Absence of an insight is not evidence that no pattern exists.",
            )
        )

    return {
        "farm": {"id": farm.id, "name": farm.farm_name},
        "total_records": total_records,
        "insights": insights,
        "sufficient_data": True,
        "analysis": {
            "disease_history": disease,
            "yield_history": yields,
            "soil_changes": soil,
            "correlations": correlations,
            "disease_evaluation": disease_evaluation,
        },
    }
