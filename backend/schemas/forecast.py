from datetime import date, datetime

from pydantic import BaseModel, Field

from ml.predict import MAX_FORECAST_MONTHS, MIN_FORECAST_MONTHS


class ForecastRequest(BaseModel):
    months: int = Field(
        default=6,
        ge=MIN_FORECAST_MONTHS,
        le=MAX_FORECAST_MONTHS,
        description="Number of months to forecast",
    )


class MonthlyForecast(BaseModel):
    date: date

    predicted_sales: float = Field(ge=0, allow_inf_nan=False)


class ForecastResponse(BaseModel):
    model_name: str

    model_version: str

    historical_end_date: date

    forecast_months: int = Field(ge=MIN_FORECAST_MONTHS, le=MAX_FORECAST_MONTHS)

    forecast_start: date

    forecast_end: date

    total_predicted_sales: float = Field(ge=0, allow_inf_nan=False)

    average_monthly_sales: float = Field(ge=0, allow_inf_nan=False)

    forecasts: list[MonthlyForecast]


class SavedForecastPrediction(BaseModel):
    date: date
    predicted_sales: float


class SavedForecastRun(BaseModel):
    id: int
    model_name: str
    model_version: str
    forecast_duration: int
    forecast_start: date
    forecast_end: date
    total_predicted_sales: float
    average_monthly_sales: float
    created_at: datetime
    predictions: list[SavedForecastPrediction]
