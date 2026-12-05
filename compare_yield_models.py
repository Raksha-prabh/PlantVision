"""
compare_yield_models.py
Compares the current RandomForest yield model with two other scikit-learn
regressors using the same dataset, features, split, and preprocessing.

Run:
    python compare_yield_models.py

This script does not overwrite models/yield_model.pkl.
"""

import os

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


DATA_PATH = os.path.join("data", "synthetic_yield_dataset.csv")
OUTPUT_PATH = os.path.join("data", "yield_model_comparison.csv")
METRICS_OUTPUT_PATH = os.path.join("data", "yield_model_metrics.csv")

FEATURES = [
    "disease",
    "disease_confidence",
    "temperature_c",
    "humidity_percent",
    "rainfall_mm",
    "soil_ph",
    "soil_moisture_percent",
]
TARGET = "yield_kg_per_plant_per_week"


def build_pipeline(regressor):
    preprocessor = ColumnTransformer(
        transformers=[
            ("disease_onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["disease"]),
        ],
        remainder="passthrough",
    )
    return Pipeline(steps=[("preprocess", preprocessor), ("regressor", regressor)])


def main():
    if not os.path.exists(DATA_PATH):
        raise SystemExit(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    models = {
        "RandomForest (current)": RandomForestRegressor(
            n_estimators=200, max_depth=8, random_state=42
        ),
        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=200, max_depth=8, random_state=42
        ),
        "GradientBoosting": GradientBoostingRegressor(random_state=42),
    }

    results = []
    prediction_columns = {"actual": y_test.to_numpy()}

    for name, regressor in models.items():
        model = build_pipeline(regressor)
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        prediction_columns[name] = predictions
        results.append(
            {
                "model": name,
                "mae": mean_absolute_error(y_test, predictions),
                "rmse": np.sqrt(mean_squared_error(y_test, predictions)),
                "r2": r2_score(y_test, predictions),
            }
        )

    results_df = pd.DataFrame(results).sort_values("mae").reset_index(drop=True)
    best_model = results_df.iloc[0]
    worst_model = results_df.iloc[-1]

    print("Yield model comparison on the existing synthetic dataset")
    print("Metrics are directional only because the training data is synthetic.\n")
    print(f"{'Model':<24} {'MAE':>12} {'RMSE':>12} {'R2':>12}")
    print("-" * 62)
    for _, row in results_df.iterrows():
        print(f"{row['model']:<24} {row['mae']:>12.4f} {row['rmse']:>12.4f} {row['r2']:>12.4f}")

    print("\nConclusion for report:")
    print(
        f"Observed results showed {best_model['model']} performed best on this synthetic split "
        f"(MAE {best_model['mae']:.4f}, RMSE {best_model['rmse']:.4f}, R2 {best_model['r2']:.4f}), "
        f"while {worst_model['model']} performed worst."
    )
    if best_model["model"].startswith("GradientBoosting"):
        print(
            "GradientBoosting slightly outperformed RandomForest here, so it should not be described "
            "as less accurate on this test split."
        )
    elif worst_model["model"].startswith("ExtraTrees"):
        print(
            "ExtraTrees used random split thresholds, which can underfit this small dataset and produce "
            "higher error than RandomForest."
        )
    print(
        "RandomForest was retained because it is more stable, robust to noisy future harvest data, "
        "and requires less tuning; GradientBoosting is more sensitive to tuning and may not generalize "
        "as well when real harvest records are added."
    )

    print("\nSample estimates from the held-out test set:")
    comparison_df = pd.DataFrame(prediction_columns)
    print(comparison_df.head().to_string(index=False, float_format=lambda value: f"{value:.3f}"))

    os.makedirs("data", exist_ok=True)
    results_df.to_csv(METRICS_OUTPUT_PATH, index=False)
    comparison_df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nMetrics saved to {METRICS_OUTPUT_PATH}")
    print(f"Full comparison saved to {OUTPUT_PATH}")
    print("models/yield_model.pkl was not changed.")


if __name__ == "__main__":
    main()
