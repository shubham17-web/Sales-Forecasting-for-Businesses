# Docker Verification

## Engine

- Docker: 29.10.2
- Docker Compose: v5.8.1
- Docker Engine: connected
- Docker Desktop Linux context: active
- WSL2 kernel: active
- `docker run hello-world`: passed
- `docker info`: passed

## Compose validation

Compose validation passed with isolated values for:

- `POSTGRES_DB=sales_verification`
- `POSTGRES_USER=sales_app`
- `POSTGRES_PASSWORD` set only for the local verification shell

No Supabase `DATABASE_URL` was inherited by the container stack.

## Image build

Both images passed:

- `sales-forecasting-for-businesses-backend:latest`
- `sales-forecasting-for-businesses-frontend:latest`

The backend image includes ML modules, model artifacts, data, Alembic and seed
scripts. Both images use Python 3.11.18 dependencies from `uv.lock` and run as
non-root users.

## Runtime status

| Container | Status |
|---|---|
| PostgreSQL 16 | Healthy |
| FastAPI backend | Healthy |
| Streamlit frontend | Running |

Backend startup:

- Applied Alembic revision `20261228_001`
- Seeded 48 historical records on first startup
- Seeded 0 records on repeat/idempotency checks
- Loaded historical data and model artifacts
- Served `/health` and `/ready` with HTTP 200

## API verification

The containerized backend verified:

- Sales history: 200
- Sales summary: 200
- Model info: 200
- Model evaluation: 200
- Forecast durations 1, 3, 6 and 12: 200
- Invalid forecast 0, 13 and text input: 422
- Forecast run history: 200

## Persistence verification

Persistence was temporarily enabled using an override outside the repository.
The isolated PostgreSQL database created:

- 1 forecast run
- 3 forecast predictions
- Correct 2018-01-01 through 2018-03-01 dates
- Monthly values: 42180.72, 33387.32, 69700.88
- Correct total 145268.92 and average 48422.97

PostgreSQL foreign-key rollback injection passed in an isolated transaction.
Persistence was restored to false. Public POST forecast persistence returned
503. A backend restart retained 48 historical sales, 1 forecast run and 3
predictions in the persistent volume.

## Networking

- Frontend container connected to backend through `http://backend:8000`
- Backend connected to PostgreSQL through the Compose `postgres` hostname
- Host mappings verified: 8000 and 8501
- PostgreSQL mapped locally for verification on port 5432

## Cleanup

Containers were stopped with `docker compose stop`. The verification volume
was not deleted and `docker compose down -v` was not used.
