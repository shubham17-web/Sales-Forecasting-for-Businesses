# Sales Forecasting for Businesses V2

An end-to-end machine learning application that combines monthly sales
forecasting, FastAPI analytics services, PostgreSQL-ready persistence,
and a Streamlit dashboard.

## Features

- 48 monthly historical observations from January 2014 through December 2017
- Dynamic forecasts from 1 to 12 months
- Historical sales history and KPI summaries
- Model metadata and model-comparison evaluation endpoints
- SQLAlchemy 2 and Alembic database integration
- Idempotent historical sales and model metadata ingestion
- Optional atomic forecast-run persistence
- Streamlit dashboard backed by FastAPI
- Docker and Docker Compose configuration
- Automated tests and GitHub Actions CI

## Actual model performance

The saved `Categorical Seasonal Regression` model reports:

| Metric | Value |
|---|---:|
| MAE | 10,793.885226388882 |
| RMSE | 14,557.846785066857 |
| MAPE | 17.253757765366306% |

The holdout has 12 observations, and the production model was retrained on
all 48 historical observations. The holdout is therefore model-selection
evaluation, not a completely independent final assessment.

The live Supabase verification also confirmed the saved MAPE value
`17.253757765366306%`; an independent recalculation with the existing
chronological 36/12 split produced the same result.

## Architecture

```mermaid
flowchart LR
    A[Clean CSV Dataset] --> B[ML Preprocessing]
    B --> C[Feature Engineering]
    C --> D[Model Training and Evaluation]
    D --> E[Joblib Artifact and JSON/CSV Metadata]
    E --> F[FastAPI Services]
    F --> G[Streamlit Dashboard]
    F --> H[(PostgreSQL or SQLite)]
```

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | API welcome |
| GET | `/health` | Liveness |
| GET | `/ready` | Resource readiness |
| GET | `/api/v1/forecast?months=6` | Generate forecast |
| POST | `/api/v1/forecast/runs` | Save forecast when enabled |
| GET | `/api/v1/forecast/runs` | Paginated forecast history |
| GET | `/api/v1/forecast/runs/{run_id}` | Saved forecast detail |
| GET | `/api/v1/sales/history` | Historical monthly records |
| GET | `/api/v1/sales/summary` | Historical KPI summary |
| GET | `/api/v1/model/info` | Selected model metadata |
| GET | `/api/v1/model/evaluation` | Candidate model results |
| GET | `/docs` | Swagger UI |

## Local setup

```powershell
uv sync --dev
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe scripts\seed_database.py
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

In another terminal:

```powershell
$env:BACKEND_BASE_URL="http://127.0.0.1:8000"
.\.venv\Scripts\streamlit.exe run frontend/app.py
```

## Database

The default local database is SQLite. Set `DATABASE_URL` for PostgreSQL:

```text
postgresql+psycopg://user:password@host:5432/database?sslmode=require
```

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe scripts\seed_database.py
```

## Docker
Docker Desktop 29.10.2 and Compose v5.8.1 were verified. The backend and
frontend images built successfully, and an isolated PostgreSQL 16 stack passed
migration, seed, health, API, persistence and restart verification.

```powershell
Copy-Item .env.docker.example .env.docker
$env:POSTGRES_DB="sales_verification"
$env:POSTGRES_USER="sales_app"
$env:POSTGRES_PASSWORD="<choose-a-local-password>"
docker compose config --quiet
docker compose build
docker compose up --build
```

Do not use Supabase credentials for this local verification stack. Keep
`FORECAST_PERSISTENCE_ENABLED=false` unless explicitly testing persistence in
the isolated environment.

## Test and quality

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q --cov=backend --cov=ml --cov=frontend --cov-report=term-missing
.\.venv\Scripts\ruff.exe check .
```

Current verified baseline: 62 tests passed.

## Phase 7 deployment status

As of the reviewed V2 verification:

- Public frontend: https://sales-forecasting-for-businesses-jh2htqbgs5bzpmgy3qhgkm.streamlit.app/
- Public backend: https://sales-forecasting-for-businesses.onrender.com
- Public Swagger: https://sales-forecasting-for-businesses.onrender.com/docs
- Branch: `version-2`
- Fix commit: `54aec2c`
- GitHub Actions: PASS
- Streamlit Forecast History: PASS - the public demo displays "Forecast history is disabled in the public demo for security reasons."
- Public write endpoint: PASS - forecast persistence remains 503/disabled
- Test suite: 65 passed
- Ruff: passed
- Supabase RLS hardening is complete and verified
- Public forecast persistence is disabled
