# Database Design

The normalized schema contains:

- `historical_sales`: unique monthly observations
- `model_versions`: trained model metadata and metrics
- `forecast_runs`: saved forecast request summaries
- `forecast_predictions`: monthly predictions linked to forecast runs

Foreign keys use restricted model-version deletion and cascading
forecast-prediction deletion. Monetary values use `Numeric` columns.
Forecast run and prediction creation is committed in one transaction.

Use Alembic migrations first:

```powershell
alembic upgrade head
python scripts/seed_database.py
```

The seed script is idempotent: existing historical months and model versions
are not duplicated.

## Supabase verification

The live Supabase database was verified with migration revision
`20261228_001`. It contains 48 historical sales records, one model version,
one verification forecast run and three verification predictions.
Row-level security is currently disabled on the application tables, and
Supabase `anon` and `authenticated` roles have table grants. This is a security
finding that should be addressed before exposing the Supabase Data API or
publicly enabling persistence.
