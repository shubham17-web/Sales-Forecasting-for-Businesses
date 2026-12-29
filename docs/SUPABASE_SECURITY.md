# Supabase Security Review

## Current audit findings

All application tables and sequences are owned by `postgres`. At the time of
audit, RLS was disabled on every application table and no RLS policies existed.
The `anon` and `authenticated` roles had broad table and sequence privileges,
including direct write and truncate privileges.

The backend currently authenticates as `postgres` through the Session pooler,
so a direct backend role can continue migrations and application queries.

## Intended architecture

The intended public architecture is:

```text
Streamlit -> FastAPI -> PostgreSQL
```

The browser and Streamlit frontend do not need Supabase Data API credentials.
Supabase tables should not be directly accessible to the public roles.

## Proposed remediation

The reviewable script is at:

- `scripts/security/supabase_harden.sql`

It will:

- Revoke table privileges from `anon` and `authenticated`
- Revoke sequence privileges
- Revoke public-schema privileges
- Revoke future default table and sequence privileges
- Enable RLS on application tables
- Preserve migration access for `postgres`

The script does not enable RLS policies for public roles because no public
Data API access is intended. The dedicated `sales_app` role remains an optional
future implementation and is documented in commented SQL.

The rollback script is:

- `scripts/security/rollback_supabase_harden.sql`

## Applied verification

Supabase security hardening has been approved and applied. Direct `anon` and
`authenticated` SELECT attempts return SQLSTATE `42501` for
`public.historical_sales`. RLS is enabled on all four application tables.
Existing row counts and the Alembic revision were preserved.

Public forecast history remains disabled through
`FORECAST_PERSISTENCE_ENABLED=false`. The public history endpoints return 503
without querying private forecast records.

Read-only RLS verification:

```sql
SELECT relname, relrowsecurity, relforcerowsecurity
FROM pg_class
WHERE relname IN (
  'historical_sales',
  'model_versions',
  'forecast_runs',
  'forecast_predictions'
);
```
