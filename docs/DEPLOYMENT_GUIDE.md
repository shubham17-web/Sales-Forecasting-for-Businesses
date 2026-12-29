# Deployment Guide

## Docker

Set local PostgreSQL values in the shell and do not reuse Supabase credentials:

```powershell
$env:POSTGRES_DB="sales_verification"
$env:POSTGRES_USER="sales_app"
$env:POSTGRES_PASSWORD="<local-only-password>"
docker compose config --quiet
docker compose build
docker compose up -d
docker compose ps
docker compose logs --tail=100
```

Stop containers without deleting the volume:

```powershell
docker compose stop
```

## Render

Render configuration is in `render.yaml`. Configure `DATABASE_URL` in the
Render dashboard and keep persistence disabled for public use.

Required environment variables:

- `DATABASE_URL`
- `ENVIRONMENT=production`
- `DEBUG=false`
- `LOG_LEVEL=INFO`
- `FORECAST_PERSISTENCE_ENABLED=false`

## Supabase

Use the PostgreSQL connection URL with psycopg and `sslmode=require`.

Run migrations and seeding from the deployment environment:

```powershell
uv run alembic upgrade head
uv run python scripts/seed_database.py
```

Supabase RLS/role hardening is active. Public forecast persistence remains
disabled with `FORECAST_PERSISTENCE_ENABLED=false`.

## Streamlit Community Cloud

Deploy `frontend/app.py` and set:

```text
BACKEND_BASE_URL=https://sales-forecasting-for-businesses.onrender.com
```

Use Streamlit secrets for deployment settings. Do not place database
credentials in the frontend.

Set `API_TIMEOUT_SECONDS=30` for the public frontend to tolerate Render cold
starts. The API client retries transient timeout and connection failures three
times without retrying HTTP 4xx/5xx responses.
