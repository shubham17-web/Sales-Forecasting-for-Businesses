import os

test_database_url = os.getenv("TEST_DATABASE_URL")

if test_database_url:
    os.environ["DATABASE_URL"] = test_database_url
else:
    os.environ["DATABASE_URL"] = "sqlite://"

os.environ["FORECAST_PERSISTENCE_ENABLED"] = "false"

if test_database_url:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from backend.database import models  # noqa: F401
    from backend.database.base import Base
    from backend.database.repositories import (
        seed_historical_sales,
        upsert_model_version,
    )
    from backend.services.sales_service import get_monthly_sales
    from ml.preprocessing import preprocess_data
    from ml.serialization import load_metadata

    test_engine = create_engine(test_database_url, pool_pre_ping=True)
    Base.metadata.create_all(test_engine)

    with Session(test_engine) as session:
        monthly = preprocess_data()
        records = [
            {
                "date": row["date"].date().isoformat(),
                "sales": float(row["sales"]),
            }
            for row in monthly.to_dict(orient="records")
        ]
        seed_historical_sales(session, records)
        upsert_model_version(session, load_metadata())

    get_monthly_sales.cache_clear()
