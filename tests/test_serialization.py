import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from ml.features import create_features
from ml.serialization import load_metadata, load_model


def test_load_model():

    model = load_model()

    assert isinstance(model, Pipeline)

    assert hasattr(model, "predict")


def test_load_metadata():

    metadata = load_metadata()

    required_keys = [
        "model_name",
        "model_version",
        "start_date",
        "last_date",
        "metrics",
    ]

    for key in required_keys:
        assert key in metadata


def test_metadata_metrics():

    metadata = load_metadata()

    metrics = metadata["metrics"]

    assert metrics["MAE"] >= 0

    assert metrics["RMSE"] >= 0

    assert metrics["MAPE"] is None or metrics["MAPE"] >= 0


def test_loaded_model_prediction():

    model = load_model()

    metadata = load_metadata()

    df = pd.DataFrame(
        {"date": [pd.Timestamp(metadata["last_date"]) + pd.offsets.MonthBegin(1)]}
    )

    featured_data = create_features(df, start_date=metadata["start_date"])

    X = featured_data.drop(columns=["date"])

    predictions = model.predict(X)

    assert len(predictions) == 1

    assert np.isfinite(predictions).all()
