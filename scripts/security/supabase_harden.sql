-- APPROVAL REQUIRED: review and execute only after user approval.
\set ON_ERROR_STOP on

BEGIN;

REVOKE ALL PRIVILEGES ON TABLE
    public.historical_sales,
    public.model_versions,
    public.forecast_runs,
    public.forecast_predictions,
    public.alembic_version
FROM anon, authenticated;

REVOKE ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public
FROM anon, authenticated;

REVOKE ALL ON SCHEMA public FROM anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
REVOKE ALL ON TABLES FROM anon, authenticated;

ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
REVOKE ALL ON SEQUENCES FROM anon, authenticated;

ALTER TABLE public.historical_sales ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.model_versions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.forecast_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.forecast_predictions ENABLE ROW LEVEL SECURITY;

-- Optional dedicated backend role:
-- CREATE ROLE sales_app LOGIN;
-- GRANT USAGE ON SCHEMA public TO sales_app;
-- GRANT SELECT ON public.historical_sales, public.model_versions TO sales_app;
-- GRANT SELECT, INSERT ON public.forecast_runs TO sales_app;
-- GRANT SELECT, INSERT ON public.forecast_predictions TO sales_app;
-- GRANT USAGE, SELECT ON SEQUENCE
--     public.forecast_runs_id_seq,
--     public.forecast_predictions_id_seq
-- TO sales_app;

COMMIT;
