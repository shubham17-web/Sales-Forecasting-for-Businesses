import pandas as pd
import pytest

from ml.features import create_features, prepare_training_data


def test_feature_columns():

    df = pd.DataFrame({"date": ["2017-01-01"], "sales": [1000]})

    result = create_features(df)

    required_columns = ["time_index", "month", "month_sin", "month_cos"]

    for column in required_columns:
        assert column in result.columns


def test_time_index():

    df = pd.DataFrame({"date": ["2014-01-01", "2014-02-01", "2014-03-01"]})

    result = create_features(df)

    assert result["time_index"].tolist() == [0, 1, 2]


def test_future_time_index():

    df = pd.DataFrame({"date": ["2018-01-01"]})

    result = create_features(df, start_date="2014-01-01")

    assert result["time_index"].iloc[0] == 48


def test_cyclical_encoding():

    df = pd.DataFrame({"date": ["2014-01-01"]})

    result = create_features(df)

    assert result["month_sin"].iloc[0] == pytest.approx(0)

    assert result["month_cos"].iloc[0] == pytest.approx(1)


def test_prepare_training_data():

    df = pd.DataFrame({"date": ["2014-01-01", "2014-02-01"], "sales": [1000, 2000]})

    result = create_features(df)

    X, y = prepare_training_data(result)

    assert X.shape == (2, 3)

    assert y.shape == (2,)

    assert y.tolist() == [1000, 2000]


def test_original_dataframe_unchanged():

    df = pd.DataFrame({"date": ["2014-01-01"]})

    create_features(df)

    assert list(df.columns) == ["date"]
