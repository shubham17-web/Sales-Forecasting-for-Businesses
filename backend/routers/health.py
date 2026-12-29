from fastapi import APIRouter, Response

from backend.core.config import settings
from backend.database.session import engine
from backend.services.sales_service import get_monthly_sales
from ml.predict import get_model_artifacts
from ml.serialization import METADATA_PATH, MODEL_PATH

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@router.get("/ready")
def readiness_check(response: Response):
    missing = []

    if not MODEL_PATH.exists():
        missing.append("model")
    if not METADATA_PATH.exists():
        missing.append("model_metadata")

    try:
        get_monthly_sales()
    except Exception:  # noqa: BLE001
        missing.append("historical_data")

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1").scalar()
    except Exception:  # noqa: BLE001
        missing.append("database")

    try:
        get_model_artifacts()
    except Exception:  # noqa: BLE001
        missing.append("model_artifacts")

    if missing:
        response.status_code = 503
        return {
            "status": "not_ready",
            "missing_resources": missing,
        }

    return {
        "status": "ready",
        "missing_resources": [],
    }
