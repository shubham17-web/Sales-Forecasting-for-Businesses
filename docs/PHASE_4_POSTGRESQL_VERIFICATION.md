# Phase 4 — Supabase PostgreSQL Verification

## Connection and migration

The application uses `postgresql+psycopg` and the Supabase Session pooler
through `DATABASE_URL`. `sslmode=require` was added explicitly to the local
connection URL. The server reports PostgreSQL 17.12 and SSL support.

Alembic reported:

- Context: PostgreSQL
- Migration mode: transactional DDL
- Current revision: `20261228_001`
- Alembic head: `20261228_001`

## Seed verification

The first seed inserted 48 historical sales records. The second seed inserted
0 additional records, confirming idempotency.

## Actual table state

| Table | Count |
|---|---:|
| historical_sales | 48 |
| model_versions | 1 |
| forecast_runs | 1 verification record |
| forecast_predictions | 3 verification records |
| alembic_version | 1 |

The verification forecast run remains in Supabase and was not deleted.

## Historical sales

- Earliest: 2014-01-01
- Latest: 2017-12-01
- Observations: 48
- Total sales: 2297200.88
- Average: 47858.35
- Highest: 118447.83
- Lowest: 4519.89
- Duplicate dates: 0
- Missing month/sales values: 0

The database values differ from source CSV rounding by at most a few cents
because PostgreSQL stores the monthly sums with `Numeric(12, 2)`.

## Model metadata

The database model row matches `artifacts/model_metadata.json`:

- Categorical Seasonal Regression
- Version 1.0.0
- Training samples 36
- Testing samples 12
- Final training samples 48
- MAE 10793.885226388882
- RMSE 14557.846785066857
- MAPE 17.253757765366306%

The earlier 20.2537577653663% MAPE result does not match the current artifact
or an independent recalculation. Re-running the existing chronological 36/12
holdout methodology produced 17.253757765366306%; the 20% value was stale or
from a different methodology.

## API verification

All read endpoints verified with HTTP 200 against Supabase, including sales,
model, forecast and saved forecast history. Invalid durations 0 and 13 and text
input verified with HTTP 422.

Readiness reported status `ready` with no missing resources.

## Forecast persistence

Persistence was enabled only for localhost verification. A 3-month forecast
run was created with 2018-01-01 through 2018-03-01 and exactly three
predictions:

- 42180.72
- 33387.32
- 69700.88

The saved run total was 145268.92 and average was 48422.97. The saved values
matched a fresh generated forecast exactly. Persistence was restored to false.

## Transaction verification

The live forecast run and predictions were committed as one operation.
The repository also has explicit rollback handling, and a commit-failure
integration test passed against an isolated SQLite session.
PostgreSQL-specific failure-injection rollback testing was not performed
destructively against Supabase.

## Security findings

No real credentials or private keys are tracked. `.env` is Git ignored and
was not printed. Live PostgreSQL tables have RLS disabled and broad grants
for Supabase `anon`, `authenticated` and `service_role` roles. These settings
require a security review before exposing Supabase Data API access.

No Supabase permission or RLS policy was changed during verification.

## Remaining limitations

- PostgreSQL-specific rollback failure injection was not run against Supabase.
- Public deployment was not performed.
- Docker container verification remains outside this Phase 4 scope.
