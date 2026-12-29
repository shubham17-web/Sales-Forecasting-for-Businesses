# V1 to V2

V1 provided direct data analysis, SQL, a Streamlit application, static forecast
CSV files, and Power BI assets. V2 preserves those assets while introducing a
modular FastAPI service, reusable ML services, Pydantic contracts, cached
historical data and model artifacts, SQLAlchemy/Alembic persistence, and an
API-backed Streamlit application.

The original `app.py` remains available. The new frontend is in `frontend/`,
so existing V1 behavior is not overwritten.
