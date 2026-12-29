from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.base import Base
from backend.database.models import ForecastPrediction, ForecastRun
from backend.database.repositories import (
    create_forecast_run,
    seed_historical_sales,
    upsert_model_version,
)
from backend.services.forecast_service import (
    get_sales_forecast,
    get_saved_forecast_runs,
)
from ml.serialization import load_metadata


def database_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_historical_sales_seed_is_idempotent():
    db = database_session()
    records = [
        {"date": "2014-01-01", "sales": 100.0},
        {"date": "2014-02-01", "sales": 200.0},
    ]

    assert seed_historical_sales(db, records) == 2
    assert seed_historical_sales(db, records) == 0


def test_model_version_and_forecast_persistence():
    db = database_session()
    metadata = load_metadata()
    model_version = upsert_model_version(db, metadata)

    forecast = get_sales_forecast(3)
    run = create_forecast_run(db, model_version.id, forecast)

    assert run.forecast_duration == 3
    assert len(run.predictions) == 3
    assert len(get_saved_forecast_runs(db)) == 1
    assert sum(item.predicted_sales for item in db.query(ForecastPrediction).all()) > 0
    assert db.query(ForecastRun).count() == 1


def test_forecast_persistence_rolls_back_on_commit_failure(monkeypatch):
    db = database_session()
    model_version = upsert_model_version(db, load_metadata())
    forecast = get_sales_forecast(3)

    def fail_commit():
        raise RuntimeError("simulated commit failure")

    monkeypatch.setattr(db, "commit", fail_commit)

    try:
        create_forecast_run(db, model_version.id, forecast)
    except RuntimeError:
        pass
    else:
        raise AssertionError("Commit failure was not propagated")

    db.expire_all()
    assert db.query(ForecastRun).count() == 0
    assert db.query(ForecastPrediction).count() == 0
