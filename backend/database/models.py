from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from backend.database.base import Base


class HistoricalSale(Base):
    __tablename__ = "historical_sales"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    month: Mapped[date] = mapped_column(Date, nullable=False)
    sales: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    __table_args__ = (UniqueConstraint("month", name="uq_historical_sales_month"),)


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_name: Mapped[str] = mapped_column(String(200), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)
    trained_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    last_date: Mapped[date] = mapped_column(Date, nullable=False)
    training_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    testing_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    final_training_samples: Mapped[int] = mapped_column(Integer, nullable=False)
    selection_metric: Mapped[str] = mapped_column(String(20), nullable=False)
    mae: Mapped[Decimal] = mapped_column(Numeric(14, 6), nullable=False)
    rmse: Mapped[Decimal] = mapped_column(Numeric(14, 6), nullable=False)
    mape: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    sklearn_version: Mapped[str] = mapped_column(String(50), nullable=False)
    joblib_version: Mapped[str] = mapped_column(String(50), nullable=False)
    artifact_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    forecast_runs: Mapped[list["ForecastRun"]] = relationship(
        back_populates="model_version",
    )

    __table_args__ = (
        UniqueConstraint(
            "model_name",
            "model_version",
            name="uq_model_name_version",
        ),
    )


class ForecastRun(Base):
    __tablename__ = "forecast_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    model_version_id: Mapped[int] = mapped_column(
        ForeignKey("model_versions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    forecast_duration: Mapped[int] = mapped_column(Integer, nullable=False)
    forecast_start: Mapped[date] = mapped_column(Date, nullable=False)
    forecast_end: Mapped[date] = mapped_column(Date, nullable=False)
    total_predicted_sales: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )
    average_monthly_sales: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    model_version: Mapped["ModelVersion"] = relationship(
        back_populates="forecast_runs",
    )
    predictions: Mapped[list["ForecastPrediction"]] = relationship(
        back_populates="forecast_run",
        cascade="all, delete-orphan",
    )


class ForecastPrediction(Base):
    __tablename__ = "forecast_predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    forecast_run_id: Mapped[int] = mapped_column(
        ForeignKey("forecast_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    forecast_date: Mapped[date] = mapped_column(Date, nullable=False)
    predicted_sales: Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    forecast_run: Mapped["ForecastRun"] = relationship(
        back_populates="predictions",
    )

    __table_args__ = (
        UniqueConstraint(
            "forecast_run_id",
            "forecast_date",
            name="uq_forecast_run_date",
        ),
    )
