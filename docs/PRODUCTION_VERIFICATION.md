# Production Verification

## Status

No public production URLs have been created or verified. Render and Streamlit
Community Cloud configuration is prepared, but external deployment requires
explicit approval and platform account access.

GitHub branch `version-2` and commit `e8bdbb8` are pushed. GitHub Actions CI
run 1 completed successfully.

## Render configuration

Configured for:

- Python runtime
- uv dependency installation
- Uvicorn on `0.0.0.0:$PORT`
- `/health` health check
- `ENVIRONMENT=production`
- `DEBUG=false`
- `FORECAST_PERSISTENCE_ENABLED=false`
- Supabase `DATABASE_URL` supplied by Render environment settings
- `sslmode=require`

Post-deployment verification must include health, ready, Swagger, sales,
model, forecast and disabled persistence POST behavior.

## Streamlit configuration

The frontend entry point is `frontend/app.py`. `BACKEND_BASE_URL` must point
to the public Render URL. Database credentials must remain backend-only.

## Pending public checks

- Public backend URL
- Public Swagger URL
- Public frontend URL
- Browser interaction
- Forecast CSV download
- Public readiness
- Supabase connection from backend
- Public write endpoint disabled
- Error response secret exposure review
