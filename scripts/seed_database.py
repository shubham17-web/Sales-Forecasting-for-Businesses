import sys
from pathlib import Path

# ruff: noqa: E402

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from alembic.config import Config

from alembic import command
from backend.database.repositories import (
    seed_historical_sales,
    upsert_model_version,
)
from backend.database.session import SessionLocal
from ml.preprocessing import preprocess_data
from ml.serialization import load_metadata


def main() -> None:
    alembic_config = Config(str(BASE_DIR / "alembic.ini"))
    alembic_config.set_main_option("script_location", str(BASE_DIR / "alembic"))
    command.upgrade(alembic_config, "head")

    monthly_sales = preprocess_data()
    records = [
        {
            "date": row["date"].date().isoformat(),
            "sales": float(row["sales"]),
        }
        for row in monthly_sales.to_dict(orient="records")
    ]
    db = SessionLocal()
    try:
        inserted = seed_historical_sales(db, records)
        upsert_model_version(db, load_metadata())
        print(f"Seeded {inserted} historical sales records.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
