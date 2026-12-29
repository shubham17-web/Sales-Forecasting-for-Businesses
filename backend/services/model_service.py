import json
import math

import pandas as pd

from ml.serialization import (
    EVALUATION_PATH,
    METADATA_PATH,
)


def get_model_info() -> dict:
    if not METADATA_PATH.exists():
        raise FileNotFoundError("Model metadata not found")

    with open(METADATA_PATH, encoding="utf-8") as file:
        metadata = json.load(file)

    metrics = metadata["metrics"]

    mape = metrics.get("MAPE")
    if mape is None or not math.isfinite(float(mape)):
        mape = None

    return {
        "model_name": metadata["model_name"],
        "model_version": metadata["model_version"],
        "start_date": metadata["start_date"],
        "last_date": metadata["last_date"],
        "training_samples": metadata["training_samples"],
        "testing_samples": metadata["testing_samples"],
        "final_training_samples": metadata["final_training_samples"],
        "selection_metric": metadata["selection_metric"],
        "metrics": {
            "MAE": float(metrics["MAE"]),
            "RMSE": float(metrics["RMSE"]),
            "MAPE": mape,
        },
        "trained_at": metadata["trained_at"],
        "sklearn_version": metadata["sklearn_version"],
        "joblib_version": metadata["joblib_version"],
    }


def get_model_evaluation() -> dict:
    if not EVALUATION_PATH.exists():
        raise FileNotFoundError("Model evaluation file not found")

    results = pd.read_csv(EVALUATION_PATH)
    records = []

    for row in results.to_dict(orient="records"):
        mape = row.get("MAPE")
        if pd.isna(mape) or not math.isfinite(float(mape)):
            mape = None

        records.append(
            {
                "Model": str(row["Model"]),
                "MAE": float(row["MAE"]),
                "RMSE": float(row["RMSE"]),
                "MAPE": mape,
            }
        )

    info = get_model_info()

    return {
        "best_model": info["model_name"],
        "selection_metric": info["selection_metric"],
        "results": records,
    }
