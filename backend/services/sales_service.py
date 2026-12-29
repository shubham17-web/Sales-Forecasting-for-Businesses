from functools import lru_cache

import pandas as pd
from sqlalchemy import text

from backend.core.config import settings
from backend.database.session import engine
from ml.preprocessing import preprocess_data


@lru_cache(maxsize=1)
def get_monthly_sales() -> pd.DataFrame:
    """Load and cache historical monthly sales."""

    if settings.DATABASE_URL.startswith("postgresql"):
        monthly_sales = pd.read_sql(
            text("SELECT month AS date, sales FROM historical_sales ORDER BY month"),
            engine,
        )
        monthly_sales["date"] = pd.to_datetime(monthly_sales["date"])
        monthly_sales["sales"] = pd.to_numeric(
            monthly_sales["sales"],
            errors="raise",
        )
        if monthly_sales.empty:
            raise ValueError("Historical sales table is empty")
        return monthly_sales

    monthly_sales = preprocess_data()

    return monthly_sales


def get_sales_history() -> dict:
    """Return historical monthly sales records."""

    df = get_monthly_sales().copy()

    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

    return {
        "start_date": df["date"].iloc[0],
        "end_date": df["date"].iloc[-1],
        "total_months": len(df),
        "records": df.to_dict(orient="records"),
    }


def get_sales_summary() -> dict:
    """Calculate historical sales statistics."""

    df = get_monthly_sales().copy()

    highest_index = df["sales"].idxmax()

    lowest_index = df["sales"].idxmin()

    return {
        "start_date": df["date"].iloc[0].date(),
        "end_date": df["date"].iloc[-1].date(),
        "total_months": len(df),
        "total_sales": round(float(df["sales"].sum()), 2),
        "average_monthly_sales": round(float(df["sales"].mean()), 2),
        "highest_monthly_sales": round(float(df["sales"].max()), 2),
        "lowest_monthly_sales": round(float(df["sales"].min()), 2),
        "highest_sales_month": (df.loc[highest_index, "date"].date()),
        "lowest_sales_month": (df.loc[lowest_index, "date"].date()),
    }
