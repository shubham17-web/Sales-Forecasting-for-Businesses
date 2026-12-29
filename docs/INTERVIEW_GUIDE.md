# Interview Guide

## Project summary

This project is a chronological monthly sales forecasting application that
uses a scikit-learn regression pipeline, FastAPI, SQLAlchemy, Alembic,
PostgreSQL/Supabase and Streamlit.

## ML pipeline

The CSV is cleaned and resampled by month. Feature engineering creates a
time index, month number and cyclical sine/cosine features. The model is
evaluated on a chronological 36/12 train/test split, selected by MAE, retrained
on all 48 observations, and serialized with Joblib. The 12-month holdout is
model-selection evidence, not independent final evaluation.

## Training versus inference

Training is performed by `ml/train.py` and `ml/serialization.py`. API inference
calls `ml/predict.py`, loads the cached model and metadata, generates future
dates and calls `create_features()` consistently with training.

## FastAPI and Pydantic

Routers handle HTTP concerns, services contain business logic and Pydantic
response models validate output contracts. FastAPI's lifespan preloads the
model and dataset. `/health` is liveness while `/ready` verifies resources.

## Database

SQLAlchemy 2 models represent historical sales, model versions, forecast runs
and monthly predictions. Alembic owns migrations. Seeding is idempotent.
Forecast run and predictions use one transaction. Foreign keys and unique
constraints protect relationships and duplicate dates.

## Caching

Historical monthly sales and model artifacts use `lru_cache` to avoid repeated
file and preprocessing work. Service DataFrames are copied before mutation.

## Docker and deployment

Dockerfiles run non-root Python 3.11 containers. Compose adds PostgreSQL,
health checks and service-host networking. Render serves FastAPI and Streamlit
Community Cloud serves the API-backed frontend.

## Security

Supabase RLS is currently disabled and broad roles have grants. Remediation
must revoke public Data API privileges, enable RLS and preserve the migration
and backend roles. Live permission changes require approval.

## Common interview questions

**Why not retrain during inference?** It prevents expensive, inconsistent and
uncontrolled model changes in request time.

**How is leakage prevented?** The split is chronological and uses only earlier
samples for training.

**Why use Alembic?** It makes database schema evolution reproducible and
supports reviewable upgrades and rollback.

**Why use a transaction for forecasts?** It prevents orphaned or partial run
and prediction records.

**Why is PostgreSQL not exposed directly to Streamlit?** The architecture
keeps validation, credentials and business logic behind FastAPI.
