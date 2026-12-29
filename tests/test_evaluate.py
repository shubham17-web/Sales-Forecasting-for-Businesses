import pytest

from ml.evaluate import evaluate_model


def test_perfect_predictions():

    actual = [100, 200, 300]

    predicted = [100, 200, 300]

    metrics = evaluate_model(actual, predicted)

    assert metrics["MAE"] == 0

    assert metrics["RMSE"] == 0

    assert metrics["MAPE"] == 0


def test_known_prediction_errors():

    actual = [100, 200, 300]

    predicted = [90, 220, 270]

    metrics = evaluate_model(actual, predicted)

    assert metrics["MAE"] == pytest.approx(20)

    assert metrics["RMSE"] == pytest.approx(21.6024689947)

    assert metrics["MAPE"] == pytest.approx(10)


def test_zero_actual_sales():

    actual = [0, 100]

    predicted = [10, 90]

    metrics = evaluate_model(actual, predicted)

    assert metrics["MAPE"] is None
