-- Rollback for scripts/security/supabase_harden.sql.
\set ON_ERROR_STOP on

BEGIN;

GRANT ALL PRIVILEGES ON TABLE
    public.historical_sales,
    public.model_versions,
    public.forecast_runs,
    public.forecast_predictions,
    public.alembic_version
TO anon, authenticated;

GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public
TO anon, authenticated;

GRANT USAGE ON SCHEMA public TO anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
GRANT ALL ON TABLES TO anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
GRANT ALL ON SEQUENCES TO anon, authenticated;

ALTER TABLE public.historical_sales DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.model_versions DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.forecast_runs DISABLE ROW LEVEL SECURITY;
ALTER TABLE public.forecast_predictions DISABLE ROW LEVEL SECURITY;

COMMIT;
