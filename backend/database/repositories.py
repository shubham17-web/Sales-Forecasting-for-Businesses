from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database.models import (
    ForecastPrediction,
    ForecastRun,
    HistoricalSale,
    ModelVersion,
)


def seed_historical_sales(db: Session, records: list[dict]) -> int:
    inserted = 0
    for record in records:
        month = record["date"]
        if isinstance(month, str):
            month = date.fromisoformat(month)

        existing = db.scalar(
            select(HistoricalSale).where(HistoricalSale.month == month)
        )
        if existing is None:
            db.add(HistoricalSale(month=month, sales=record["sales"]))
            inserted += 1
    try:
        db.commit()
        return inserted
    except Exception:
        db.rollback()
        raise


def upsert_model_version(db: Session, metadata: dict) -> ModelVersion:
    model_name = metadata["model_name"]
    model_version = metadata["model_version"]
    existing = db.scalar(
        select(ModelVersion).where(
            ModelVersion.model_name == model_name,
            ModelVersion.model_version == model_version,
        )
    )
    if existing is not None:
        return existing

    from ml.serialization import MODEL_PATH

    trained_at = metadata["trained_at"]
    if isinstance(trained_at, str):
        trained_at = datetime.fromisoformat(trained_at)

    start_date = metadata["start_date"]
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    last_date = metadata["last_date"]
    if isinstance(last_date, str):
        last_date = date.fromisoformat(last_date)

    row = ModelVersion(
        model_name=model_name,
        model_version=model_version,
        trained_at=trained_at,
        start_date=start_date,
        last_date=last_date,
        training_samples=metadata["training_samples"],
        testing_samples=metadata["testing_samples"],
        final_training_samples=metadata["final_training_samples"],
        selection_metric=metadata["selection_metric"],
        mae=metadata["metrics"]["MAE"],
        rmse=metadata["metrics"]["RMSE"],
        mape=metadata["metrics"].get("MAPE"),
        sklearn_version=metadata["sklearn_version"],
        joblib_version=metadata["joblib_version"],
        artifact_path=str(MODEL_PATH),
    )
    db.add(row)
    try:
        db.commit()
        db.refresh(row)
        return row
    except Exception:
        db.rollback()
        raise


def create_forecast_run(
    db: Session,
    model_version_id: int,
    forecast: dict,
) -> ForecastRun:
    forecast_start = forecast["forecast_start"]
    if isinstance(forecast_start, str):
        forecast_start = date.fromisoformat(forecast_start)

    forecast_end = forecast["forecast_end"]
    if isinstance(forecast_end, str):
        forecast_end = date.fromisoformat(forecast_end)

    run = ForecastRun(
        model_version_id=model_version_id,
        forecast_duration=forecast["forecast_months"],
        forecast_start=forecast_start,
        forecast_end=forecast_end,
        total_predicted_sales=forecast["total_predicted_sales"],
        average_monthly_sales=forecast["average_monthly_sales"],
    )
    db.add(run)
    db.flush()

    for item in forecast["forecasts"]:
        forecast_date = item["date"]
        if isinstance(forecast_date, str):
            forecast_date = date.fromisoformat(forecast_date)
        db.add(
            ForecastPrediction(
                forecast_run_id=run.id,
                forecast_date=forecast_date,
                predicted_sales=item["predicted_sales"],
            )
        )

    try:
        db.commit()
        db.refresh(run)
        return run
    except Exception:
        db.rollback()
        raise


def list_forecast_runs(
    db: Session,
    offset: int = 0,
    limit: int = 20,
) -> list[ForecastRun]:
    statement = (
        select(ForecastRun)
        .order_by(ForecastRun.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())


def get_forecast_run(db: Session, run_id: int) -> ForecastRun | None:
    return db.scalar(select(ForecastRun).where(ForecastRun.id == run_id))
