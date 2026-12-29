import json
from datetime import UTC, datetime
from pathlib import Path

import joblib
import sklearn

from ml.train import train_models

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Artifact directory
ARTIFACT_DIR = BASE_DIR / "artifacts"

# Artifact file paths
MODEL_PATH = ARTIFACT_DIR / "forecast_model.joblib"

METADATA_PATH = ARTIFACT_DIR / "model_metadata.json"

EVALUATION_PATH = ARTIFACT_DIR / "model_evaluation.csv"


def save_model(model):
    """Save the trained ML pipeline."""

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print(f"Model saved at: {MODEL_PATH}")


def save_metadata(metadata):
    """Save model information as JSON."""

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    metadata = metadata.copy()

    metadata["model_version"] = "1.0.0"

    metadata["trained_at"] = datetime.now(UTC).isoformat()

    metadata["sklearn_version"] = sklearn.__version__

    metadata["joblib_version"] = joblib.__version__

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=4)

    print(f"Metadata saved at: {METADATA_PATH}")


def save_evaluation(results):
    """Save model comparison results."""

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    results.to_csv(EVALUATION_PATH, index=False)

    print(f"Evaluation saved at: {EVALUATION_PATH}")


def load_model():
    """Load the saved ML pipeline."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Model artifact not found. Train and save the model first."
        )

    return joblib.load(MODEL_PATH)


def load_metadata():
    """Load saved model metadata."""

    if not METADATA_PATH.exists():
        raise FileNotFoundError("Model metadata not found.")

    with open(METADATA_PATH, encoding="utf-8") as file:
        return json.load(file)


def train_and_save():
    """Train models and save deployment artifacts."""

    model, metadata, results = train_models()

    save_model(model)

    save_metadata(metadata)

    save_evaluation(results)

    return model, metadata, results


if __name__ == "__main__":
    print("Training and saving model...\n")

    model, metadata, results = train_and_save()

    print("\nBest model:", metadata["model_name"])

    print("\nModel serialization completed.")
