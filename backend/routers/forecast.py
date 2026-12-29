from typing import Annotated

# Ruff's FastAPI dependency rule is compatible with FastAPI's standard Depends usage.
# ruff: noqa: B008
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.database.dependencies import get_db
from backend.schemas.forecast import (
    ForecastRequest,
    ForecastResponse,
    SavedForecastRun,
)
from backend.services.forecast_service import (
    get_sales_forecast,
    get_saved_forecast_run,
    get_saved_forecast_runs,
    save_sales_forecast,
)


def serialize_saved_run(run) -> dict:
    return {
        "id": run.id,
        "model_name": run.model_version.model_name,
        "model_version": run.model_version.model_version,
        "forecast_duration": run.forecast_duration,
        "forecast_start": run.forecast_start,
        "forecast_end": run.forecast_end,
        "total_predicted_sales": float(run.total_predicted_sales),
        "average_monthly_sales": float(run.average_monthly_sales),
        "created_at": run.created_at,
        "predictions": [
            {
                "date": prediction.forecast_date,
                "predicted_sales": float(prediction.predicted_sales),
            }
            for prediction in run.predictions
        ],
    }


router = APIRouter(prefix="/forecast", tags=["Forecast"])


@router.get(
    "",
    response_model=ForecastResponse,
    summary="Generate monthly sales forecast",
    description=(
        "Generate dynamic monthly sales predictions "
        "using the trained machine learning model."
    ),
)
def forecast(request: Annotated[ForecastRequest, Query()]):

    return get_sales_forecast(months=request.months)


@router.post(
    "/runs",
    response_model=SavedForecastRun,
    summary="Generate and save a forecast",
)
def save_forecast(
    request: ForecastRequest,
    db: Session = Depends(get_db),
):
    if not settings.FORECAST_PERSISTENCE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Forecast persistence is disabled.",
        )

    run = save_sales_forecast(db, request.months)
    return serialize_saved_run(run)


@router.get(
    "/runs",
    response_model=list[SavedForecastRun],
    summary="List saved forecast runs",
)
def saved_forecasts(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    db: Session = Depends(get_db),
):
    if not settings.FORECAST_PERSISTENCE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Forecast history is disabled in the public demo "
                "for security reasons."
            ),
        )

    runs = get_saved_forecast_runs(db, offset=offset, limit=limit)
    return [serialize_saved_run(run) for run in runs]


@router.get(
    "/runs/{run_id}",
    response_model=SavedForecastRun,
    summary="Get a saved forecast run",
)
def saved_forecast(
    run_id: int,
    db: Session = Depends(get_db),
):
    if not settings.FORECAST_PERSISTENCE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Forecast history is disabled in the public demo "
                "for security reasons."
            ),
        )

    run = get_saved_forecast_run(db, run_id)
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Forecast run not found.",
        )
    return serialize_saved_run(run)
