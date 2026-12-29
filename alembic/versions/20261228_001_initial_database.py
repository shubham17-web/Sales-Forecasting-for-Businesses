"""Create initial database schema

Revision ID: 20261228_001
Revises: None
"""

import sqlalchemy as sa

from alembic import op

revision = "20261228_001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "historical_sales",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column("sales", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("month", name="uq_historical_sales_month"),
    )
    op.create_index(
        "ix_historical_sales_month", "historical_sales", ["month"], unique=True
    )

    op.create_table(
        "model_versions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("model_name", sa.String(length=200), nullable=False),
        sa.Column("model_version", sa.String(length=50), nullable=False),
        sa.Column("trained_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("last_date", sa.Date(), nullable=False),
        sa.Column("training_samples", sa.Integer(), nullable=False),
        sa.Column("testing_samples", sa.Integer(), nullable=False),
        sa.Column("final_training_samples", sa.Integer(), nullable=False),
        sa.Column("selection_metric", sa.String(length=20), nullable=False),
        sa.Column("mae", sa.Numeric(14, 6), nullable=False),
        sa.Column("rmse", sa.Numeric(14, 6), nullable=False),
        sa.Column("mape", sa.Numeric(14, 6), nullable=True),
        sa.Column("sklearn_version", sa.String(length=50), nullable=False),
        sa.Column("joblib_version", sa.String(length=50), nullable=False),
        sa.Column("artifact_path", sa.String(length=500), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "model_name", "model_version", name="uq_model_name_version"
        ),
    )

    op.create_table(
        "forecast_runs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("model_version_id", sa.Integer(), nullable=False),
        sa.Column("forecast_duration", sa.Integer(), nullable=False),
        sa.Column("forecast_start", sa.Date(), nullable=False),
        sa.Column("forecast_end", sa.Date(), nullable=False),
        sa.Column("total_predicted_sales", sa.Numeric(14, 2), nullable=False),
        sa.Column("average_monthly_sales", sa.Numeric(14, 2), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["model_version_id"], ["model_versions.id"], ondelete="RESTRICT"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_forecast_runs_model_version_id",
        "forecast_runs",
        ["model_version_id"],
        unique=False,
    )

    op.create_table(
        "forecast_predictions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("forecast_run_id", sa.Integer(), nullable=False),
        sa.Column("forecast_date", sa.Date(), nullable=False),
        sa.Column("predicted_sales", sa.Numeric(14, 2), nullable=False),
        sa.ForeignKeyConstraint(
            ["forecast_run_id"], ["forecast_runs.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "forecast_run_id", "forecast_date", name="uq_forecast_run_date"
        ),
    )
    op.create_index(
        "ix_forecast_predictions_forecast_run_id",
        "forecast_predictions",
        ["forecast_run_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_table("forecast_predictions")
    op.drop_table("forecast_runs")
    op.drop_table("model_versions")
    op.drop_table("historical_sales")
