from pathlib import Path

import pandas as pd

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "sales_cleaned.csv"


def load_data(file_path=DATA_PATH):
    """Load the cleaned sales dataset."""

    df = pd.read_csv(file_path)

    return df


def validate_data(df):
    """Validate required columns and values."""

    required_columns = ["Order Date", "Sales"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    if df.empty:
        raise ValueError("Dataset is empty")

    if df[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing values")

    return df


def prepare_monthly_sales(df):
    """Convert transaction data into monthly sales."""

    df = df.copy()

    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="raise")

    df["Sales"] = pd.to_numeric(df["Sales"], errors="raise")

    monthly_sales = (
        df.set_index("Order Date")["Sales"]
        .resample("MS")
        .sum(min_count=1)
        .reset_index()
    )

    monthly_sales.columns = ["date", "sales"]

    if monthly_sales["sales"].isnull().any():
        raise ValueError("Missing monthly sales observations")

    return monthly_sales


def preprocess_data(file_path=DATA_PATH):
    """Execute the complete preprocessing pipeline."""

    df = load_data(file_path)

    df = validate_data(df)

    monthly_sales = prepare_monthly_sales(df)

    return monthly_sales


if __name__ == "__main__":
    monthly_sales = preprocess_data()

    print(monthly_sales.head())

    print("\nDataset shape:", monthly_sales.shape)

    print("\nDate range:")
    print(monthly_sales["date"].min())
    print(monthly_sales["date"].max())
