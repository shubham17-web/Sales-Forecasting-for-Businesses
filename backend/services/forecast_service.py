from sqlalchemy.orm import Session

from backend.database.models import ForecastRun
from backend.database.repositories import (
    create_forecast_run,
    get_forecast_run,
    list_forecast_runs,
    upsert_model_version,
)
from ml.predict import get_forecast_summary
from ml.serialization import load_metadata


def get_sales_forecast(months: int = 6) -> dict:
    """Generate a monthly sales forecast."""

    forecast = get_forecast_summary(months)

    return forecast


def save_sales_forecast(db: Session, months: int = 6) -> ForecastRun:
    forecast = get_forecast_summary(months)
    metadata = load_metadata()
    model_version = upsert_model_version(db, metadata)
    return create_forecast_run(db, model_version.id, forecast)


def get_saved_forecast_runs(
    db: Session,
    offset: int = 0,
    limit: int = 20,
) -> list[ForecastRun]:
    return list_forecast_runs(db, offset=offset, limit=limit)


def get_saved_forecast_run(db: Session, run_id: int) -> ForecastRun | None:
    return get_forecast_run(db, run_id)
