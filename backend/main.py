import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from backend.core.config import settings
from backend.core.exceptions import (
    file_not_found_handler,
    unexpected_error_handler,
    value_error_handler,
)
from backend.routers import forecast, health, model, sales
from backend.services.sales_service import get_monthly_sales
from ml.predict import get_model_artifacts

logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("sales_forecasting")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Sales Forecasting API")
    try:
        get_monthly_sales()
        get_model_artifacts()
        logger.info("Historical data and model artifacts loaded")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Startup resource loading failed: %s", exc)

    yield

    logger.info("Shutting down Sales Forecasting API")


app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_exception_handler(FileNotFoundError, file_not_found_handler)
app.add_exception_handler(ValueError, value_error_handler)
app.add_exception_handler(Exception, unexpected_error_handler)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s status=%s duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


# Health router
app.include_router(health.router)


# Forecast router
app.include_router(forecast.router, prefix=settings.API_V1_PREFIX)


# Sales analytics router
app.include_router(sales.router, prefix=settings.API_V1_PREFIX)


# Model metadata router
app.include_router(model.router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Root"])
def root():

    return {
        "message": "Welcome to Sales Forecasting API",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "health": "/health",
        "api_prefix": settings.API_V1_PREFIX,
    }
