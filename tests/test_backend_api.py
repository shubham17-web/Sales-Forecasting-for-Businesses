import pandas as pd
from fastapi.testclient import TestClient

import backend.routers.health as health_router
import backend.services.sales_service as sales_service
from backend.core.config import settings
from backend.main import app
from backend.schemas.forecast import ForecastResponse
from backend.schemas.model import (
    ModelEvaluationResponse,
    ModelInfoResponse,
)
from backend.schemas.sales import (
    SalesHistoryResponse,
    SalesSummaryResponse,
)
from backend.services.sales_service import get_monthly_sales

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "Welcome" in response.json()["message"]


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_ready_endpoint():
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_ready_endpoint_reports_missing_resources(monkeypatch):
    class MissingResource:
        @staticmethod
        def exists():
            return False

    def unavailable():
        raise FileNotFoundError("missing")

    monkeypatch.setattr(health_router, "MODEL_PATH", MissingResource())
    monkeypatch.setattr(health_router, "METADATA_PATH", MissingResource())
    monkeypatch.setattr(health_router, "get_monthly_sales", unavailable)
    monkeypatch.setattr(health_router, "get_model_artifacts", unavailable)

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"


def test_forecast_default():
    response = client.get("/api/v1/forecast")

    assert response.status_code == 200
    ForecastResponse.model_validate(response.json())
    assert response.json()["forecast_months"] == 6


def test_forecast_valid_durations():
    for months in (1, 3, 6, 12):
        response = client.get(
            "/api/v1/forecast",
            params={"months": months},
        )

        assert response.status_code == 200
        ForecastResponse.model_validate(response.json())
        assert len(response.json()["forecasts"]) == months


def test_forecast_invalid_duration():
    response = client.get(
        "/api/v1/forecast",
        params={"months": 13},
    )

    assert response.status_code == 422


def test_forecast_invalid_input_type():
    response = client.get(
        "/api/v1/forecast",
        params={"months": "six"},
    )

    assert response.status_code == 422


def test_forecast_persistence_disabled_by_default(monkeypatch):
    monkeypatch.setattr(settings, "FORECAST_PERSISTENCE_ENABLED", False)

    response = client.post(
        "/api/v1/forecast/runs",
        json={"months": 3},
    )

    assert response.status_code == 503


def test_saved_forecast_history_disabled_by_default(monkeypatch):
    monkeypatch.setattr(settings, "FORECAST_PERSISTENCE_ENABLED", False)

    response = client.get("/api/v1/forecast/runs")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Forecast history is disabled in the public demo for security reasons."
    )


def test_saved_forecast_detail_disabled_by_default(monkeypatch):
    monkeypatch.setattr(settings, "FORECAST_PERSISTENCE_ENABLED", False)

    response = client.get("/api/v1/forecast/runs/1")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Forecast history is disabled in the public demo for security reasons."
    )


def test_saved_forecast_invalid_duration(monkeypatch):
    monkeypatch.setattr(settings, "FORECAST_PERSISTENCE_ENABLED", True)

    response = client.post(
        "/api/v1/forecast/runs",
        json={"months": 13},
    )

    assert response.status_code == 422


def test_sales_history_endpoint():
    response = client.get("/api/v1/sales/history")

    assert response.status_code == 200
    payload = SalesHistoryResponse.model_validate(response.json())
    assert payload.total_months == 48
    assert len(payload.records) == 48


def test_sales_summary_endpoint():
    response = client.get("/api/v1/sales/summary")

    assert response.status_code == 200
    SalesSummaryResponse.model_validate(response.json())


def test_model_info_endpoint():
    response = client.get("/api/v1/model/info")

    assert response.status_code == 200
    ModelInfoResponse.model_validate(response.json())


def test_model_evaluation_endpoint():
    response = client.get("/api/v1/model/evaluation")

    assert response.status_code == 200
    payload = ModelEvaluationResponse.model_validate(response.json())
    assert len(payload.results) >= 1


def test_sales_history_does_not_mutate_cached_dataframe():
    df = get_monthly_sales()
    before = df.copy(deep=True)

    response = client.get("/api/v1/sales/history")

    assert response.status_code == 200
    assert df.equals(before)


def test_postgresql_sales_loader_reads_database(monkeypatch):
    sales_service.get_monthly_sales.cache_clear()
    monkeypatch.setattr(
        sales_service.settings,
        "DATABASE_URL",
        "postgresql+psycopg://test",
    )
    monkeypatch.setattr(
        sales_service.pd,
        "read_sql",
        lambda *_args, **_kwargs: pd.DataFrame(
            {
                "date": ["2014-01-01"],
                "sales": [100.25],
            }
        ),
    )

    result = sales_service.get_monthly_sales()

    assert len(result) == 1
    assert result["sales"].tolist() == [100.25]
