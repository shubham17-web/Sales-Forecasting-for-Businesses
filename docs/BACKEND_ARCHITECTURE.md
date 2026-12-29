# Backend Architecture

FastAPI owns HTTP concerns and delegates business logic to services. Routers
validate response models and dependency-inject database sessions. ML services
reuse the existing preprocessing and prediction modules.

Startup loads the historical dataset and model artifacts into cache. `/health`
is a liveness endpoint. `/ready` verifies resource availability and returns
503 when required resources are missing.

Database persistence is SQLAlchemy 2 with Alembic migrations. Public saving is
disabled by default through `FORECAST_PERSISTENCE_ENABLED`; enabling it uses
transactions to create one forecast run and its monthly predictions atomically.
