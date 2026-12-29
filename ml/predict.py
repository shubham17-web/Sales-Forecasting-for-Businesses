from functools import lru_cache

import numpy as np
import pandas as pd

from ml.features import create_features
from ml.serialization import load_metadata, load_model

MIN_FORECAST_MONTHS = 1
MAX_FORECAST_MONTHS = 12


def validate_forecast_period(months):
    """Validate the requested forecast duration."""

    if isinstance(months, bool) or not isinstance(months, int):
        raise ValueError("Forecast months must be an integer")

    if not MIN_FORECAST_MONTHS <= months <= MAX_FORECAST_MONTHS:
        raise ValueError(
            f"Forecast months must be between "
            f"{MIN_FORECAST_MONTHS} and "
            f"{MAX_FORECAST_MONTHS}"
        )


@lru_cache(maxsize=1)
def get_model_artifacts():
    """Load and cache the trained model and metadata."""

    model = load_model()

    metadata = load_metadata()

    return model, metadata


def generate_future_dates(last_date, months):
    """Generate monthly dates after the historical dataset."""

    validate_forecast_period(months)

    last_date = pd.Timestamp(last_date)

    start_date = last_date + pd.offsets.MonthBegin(1)

    future_dates = pd.date_range(start=start_date, periods=months, freq="MS")

    return pd.DataFrame({"date": future_dates})


def generate_forecast(months=6):
    """Generate dynamic monthly sales forecasts."""

    # Step 1: Validate user input
    validate_forecast_period(months)

    # Step 2: Load saved artifacts
    model, metadata = get_model_artifacts()

    # Step 3: Generate future dates
    future_data = generate_future_dates(last_date=metadata["last_date"], months=months)

    # Step 4: Generate input features
    featured_data = create_features(future_data, start_date=metadata["start_date"])

    # Step 5: Prepare model inputs
    X_future = featured_data.drop(columns=["date"])

    # Step 6: Generate predictions
    predictions = model.predict(X_future)

    if not np.isfinite(predictions).all():
        raise ValueError("Model produced invalid predictions")

    # Step 7: Prevent negative sales forecasts
    predictions = np.maximum(predictions, 0)

    # Step 8: Prepare forecast results
    forecast_df = pd.DataFrame(
        {"date": featured_data["date"], "predicted_sales": predictions.round(2)}
    )

    return forecast_df


def get_forecast_summary(months=6):
    """Return a structured forecast response."""

    forecast_df = generate_forecast(months)

    _, metadata = get_model_artifacts()

    forecast_records = forecast_df.copy()

    forecast_records["date"] = forecast_records["date"].dt.strftime("%Y-%m-%d")

    return {
        "model_name": metadata["model_name"],
        "model_version": metadata["model_version"],
        "historical_end_date": metadata["last_date"],
        "forecast_months": months,
        "forecast_start": forecast_records["date"].iloc[0],
        "forecast_end": forecast_records["date"].iloc[-1],
        "total_predicted_sales": round(float(forecast_df["predicted_sales"].sum()), 2),
        "average_monthly_sales": round(float(forecast_df["predicted_sales"].mean()), 2),
        "forecasts": forecast_records.to_dict(orient="records"),
    }


if __name__ == "__main__":
    forecast = generate_forecast(months=6)

    print("\nMonthly Sales Forecast:")
    print(forecast.to_string(index=False))

    summary = get_forecast_summary(months=6)

    print("\nForecast Summary:")

    for key, value in summary.items():
        if key != "forecasts":
            print(f"{key}: {value}")
