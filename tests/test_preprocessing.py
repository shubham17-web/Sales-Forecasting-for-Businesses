import pandas as pd
import pytest

from ml.preprocessing import prepare_monthly_sales, preprocess_data, validate_data


def test_validate_data():

    df = pd.DataFrame({"Order Date": ["2017-01-01"], "Sales": [1000]})

    result = validate_data(df)

    assert not result.empty


def test_missing_columns():

    df = pd.DataFrame({"Sales": [1000]})

    with pytest.raises(ValueError):
        validate_data(df)


def test_empty_dataset():

    df = pd.DataFrame(columns=["Order Date", "Sales"])

    with pytest.raises(ValueError):
        validate_data(df)


def test_missing_values():

    df = pd.DataFrame({"Order Date": ["2017-01-01"], "Sales": [None]})

    with pytest.raises(ValueError):
        validate_data(df)


def test_monthly_aggregation():

    df = pd.DataFrame(
        {
            "Order Date": ["2017-01-01", "2017-01-15", "2017-02-01"],
            "Sales": [100, 200, 500],
        }
    )

    result = prepare_monthly_sales(df)

    assert len(result) == 2

    assert result["sales"].tolist() == [300, 500]


def test_preprocess_data():

    result = preprocess_data()

    assert not result.empty

    assert list(result.columns) == ["date", "sales"]

    assert result["date"].is_monotonic_increasing

    assert not result.isnull().any().any()
