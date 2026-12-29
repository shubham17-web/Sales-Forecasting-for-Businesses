import json

import numpy as np
import pandas as pd
import pytest

from ml.predict import (
    generate_forecast,
    generate_future_dates,
    get_forecast_summary,
    get_model_artifacts,
    validate_forecast_period,
)


@pytest.mark.parametrize("months", [1, 3, 6, 12])
def test_valid_forecast_period(months):

    validate_forecast_period(months)


@pytest.mark.parametrize("months", [0, -1, 13, 100, 3.5, "six", None, True])
def test_invalid_forecast_period(months):

    with pytest.raises(ValueError):
        validate_forecast_period(months)


def test_future_dates():

    result = generate_future_dates(last_date="2017-12-01", months=3)

    expected = pd.to_datetime(["2018-01-01", "2018-02-01", "2018-03-01"])

    assert result["date"].tolist() == expected.tolist()


@pytest.mark.parametrize("months", [1, 3, 6, 12])
def test_generate_forecast(months):

    result = generate_forecast(months)

    assert len(result) == months

    assert list(result.columns) == ["date", "predicted_sales"]

    assert np.isfinite(result["predicted_sales"]).all()

    assert (result["predicted_sales"] >= 0).all()


def test_forecast_start_date():

    _, metadata = get_model_artifacts()

    expected_date = pd.Timestamp(metadata["last_date"]) + pd.offsets.MonthBegin(1)

    result = generate_forecast(6)

    assert result["date"].iloc[0] == expected_date


def test_forecast_summary():

    result = get_forecast_summary(6)

    assert result["forecast_months"] == 6

    assert len(result["forecasts"]) == 6

    expected_total = sum(item["predicted_sales"] for item in result["forecasts"])

    assert result["total_predicted_sales"] == (pytest.approx(expected_total))

    assert result["average_monthly_sales"] == (
        pytest.approx(expected_total / 6, abs=0.01)
    )


def test_json_serialization():

    result = get_forecast_summary(6)

    json_result = json.dumps(result, allow_nan=False)

    assert isinstance(json_result, str)


def test_model_caching():

    get_model_artifacts.cache_clear()

    model1, _ = get_model_artifacts()

    model2, _ = get_model_artifacts()

    assert model1 is model2

    assert get_model_artifacts.cache_info().hits == 1
