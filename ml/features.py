import numpy as np
import pandas as pd

from ml.preprocessing import preprocess_data

FEATURE_COLUMNS = ["time_index", "month_sin", "month_cos"]

TARGET_COLUMN = "sales"


def create_features(df, start_date=None):
    """Generate trend and seasonal features."""

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df = df.sort_values("date").reset_index(drop=True)

    if start_date is None:
        start_date = df["date"].min()

    start_date = pd.Timestamp(start_date)

    # Trend feature
    df["time_index"] = (
        (df["date"].dt.year - start_date.year) * 12
        + df["date"].dt.month
        - start_date.month
    )

    # Extract month
    df["month"] = df["date"].dt.month

    # Cyclical seasonal features
    df["month_sin"] = np.sin(2 * np.pi * (df["month"] - 1) / 12)

    df["month_cos"] = np.cos(2 * np.pi * (df["month"] - 1) / 12)

    return df


def prepare_training_data(df):
    """Separate input features and target."""

    X = df[FEATURE_COLUMNS]

    y = df[TARGET_COLUMN]

    return X, y


if __name__ == "__main__":
    monthly_sales = preprocess_data()

    featured_data = create_features(monthly_sales)

    X, y = prepare_training_data(featured_data)

    print("Featured dataset:")
    print(featured_data.head())

    print("\nInput features:")
    print(X.head())

    print("\nTarget values:")
    print(y.head())

    print("\nX shape:", X.shape)
    print("y shape:", y.shape)
