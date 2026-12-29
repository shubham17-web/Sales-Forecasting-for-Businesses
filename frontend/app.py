import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

try:
    from frontend.api_client import APIClient, APIClientError
except ModuleNotFoundError:
    from api_client import APIClient, APIClientError

st.set_page_config(
    page_title="Sales Forecasting V2",
    page_icon=":chart_with_upwards_trend:",
    layout="wide",
)

client = APIClient(
    base_url=os.getenv("BACKEND_BASE_URL", "http://127.0.0.1:8000"),
)


@st.cache_data(ttl=300)
def fetch(path: str):
    return client.get(path)


def api_value(path: str):
    try:
        return fetch(path)
    except APIClientError as exc:
        st.error(str(exc))
        st.stop()


st.sidebar.title("Sales Forecasting V2")
page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Historical Analysis",
        "Forecast",
        "Model Performance",
        "Forecast History",
        "About",
    ],
)

if page == "Overview":
    st.title("Sales Forecasting Overview")

    summary = api_value("/api/v1/sales/summary")
    history = api_value("/api/v1/sales/history")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", f"${summary['total_sales']:,.2f}")
    col2.metric(
        "Average Monthly Sales",
        f"${summary['average_monthly_sales']:,.2f}",
    )
    col3.metric(
        "Highest Month",
        f"${summary['highest_monthly_sales']:,.2f}",
    )
    col4.metric(
        "Monthly Observations",
        f"{summary['total_months']}",
    )

    st.caption(f"Historical period: {summary['start_date']} to {summary['end_date']}.")

    history_df = pd.DataFrame(history["records"])
    history_df["date"] = pd.to_datetime(history_df["date"])

    fig = px.line(
        history_df,
        x="date",
        y="sales",
        title="Historical Monthly Sales",
        markers=True,
    )
    st.plotly_chart(fig, use_container_width=True)

elif page == "Historical Analysis":
    st.title("Historical Sales Analysis")

    history = api_value("/api/v1/sales/history")
    summary = api_value("/api/v1/sales/summary")
    df = pd.DataFrame(history["records"])
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    col1, col2 = st.columns(2)
    col1.info(
        f"Best month: {summary['highest_sales_month']} "
        f"(${summary['highest_monthly_sales']:,.2f})"
    )
    col2.info(
        f"Worst month: {summary['lowest_sales_month']} "
        f"(${summary['lowest_monthly_sales']:,.2f})"
    )

    yearly = df.groupby("year", as_index=False)["sales"].sum()
    st.plotly_chart(
        px.bar(yearly, x="year", y="sales", title="Yearly Sales"),
        use_container_width=True,
    )

    seasonal = df.groupby("month", as_index=False)["sales"].mean()
    seasonal["month_name"] = pd.to_datetime(
        seasonal["month"],
        format="%m",
    ).dt.strftime("%b")
    st.plotly_chart(
        px.bar(
            seasonal,
            x="month_name",
            y="sales",
            title="Average Sales by Calendar Month",
        ),
        use_container_width=True,
    )

elif page == "Forecast":
    st.title("Dynamic Sales Forecast")

    months = st.slider("Forecast duration", 1, 12, 6)
    if st.button("Generate Forecast", type="primary"):
        try:
            forecast = fetch(f"/api/v1/forecast?months={months}")
        except APIClientError as exc:
            st.error(str(exc))
            st.stop()

        history = api_value("/api/v1/sales/history")
        actual = pd.DataFrame(history["records"])
        actual["date"] = pd.to_datetime(actual["date"])

        predicted = pd.DataFrame(forecast["forecasts"])
        predicted["date"] = pd.to_datetime(predicted["date"])

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=actual["date"],
                y=actual["sales"],
                mode="lines",
                name="Historical",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=predicted["date"],
                y=predicted["predicted_sales"],
                mode="lines+markers",
                name="Forecast",
            )
        )
        fig.update_layout(title="Historical Sales and Forecast")
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric(
            "Total Predicted Sales",
            f"${forecast['total_predicted_sales']:,.2f}",
        )
        col2.metric(
            "Average Monthly Sales",
            f"${forecast['average_monthly_sales']:,.2f}",
        )
        col3.metric("Forecast Months", forecast["forecast_months"])

        st.caption(f"{forecast['forecast_start']} to {forecast['forecast_end']}")
        st.dataframe(predicted, use_container_width=True)
        st.download_button(
            "Download forecast CSV",
            predicted.to_csv(index=False),
            file_name="sales_forecast.csv",
            mime="text/csv",
        )
    else:
        st.info("Select a duration and generate a forecast.")

elif page == "Model Performance":
    st.title("Model Performance")

    info = api_value("/api/v1/model/info")
    evaluation = api_value("/api/v1/model/evaluation")

    col1, col2, col3 = st.columns(3)
    col1.metric("Selected Model", info["model_name"])
    col2.metric("MAE", f"{info['metrics']['MAE']:,.2f}")
    col3.metric("RMSE", f"{info['metrics']['RMSE']:,.2f}")

    mape = info["metrics"]["MAPE"]
    st.caption(f"MAPE: {mape:.2f}%" if mape is not None else "MAPE: unavailable")
    st.caption(
        f"Training samples: {info['training_samples']} | "
        f"Testing samples: {info['testing_samples']} | "
        f"Final training samples: {info['final_training_samples']}"
    )

    results = pd.DataFrame(evaluation["results"])
    if not results.empty:
        st.plotly_chart(
            px.bar(results, x="Model", y="MAE", title="Model MAE Comparison"),
            use_container_width=True,
        )
        st.dataframe(results, use_container_width=True)

elif page == "Forecast History":
    st.title("Saved Forecast History")
    try:
        runs = fetch("/api/v1/forecast/runs")
    except APIClientError as exc:
        if "disabled" in str(exc).lower():
            st.info(
                "Forecast history is disabled in the public demo for security reasons."
            )
        else:
            st.error(str(exc))
        st.stop()

    if not runs:
        st.info("No saved forecast runs are available.")
    else:
        rows = [
            {
                "Run ID": run["id"],
                "Created": run["created_at"],
                "Model": run["model_version"],
                "Months": run["forecast_duration"],
                "Total": run["total_predicted_sales"],
            }
            for run in runs
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

elif page == "About":
    st.title("About and Methodology")
    st.markdown(
        """
        This application uses a chronological monthly sales dataset,
        time-index and seasonal features, and a selected scikit-learn
        regression pipeline. The production model is loaded from a
        serialized Joblib artifact and is not retrained during prediction.

        The historical dataset ends in December 2017. Forecast values
        begin after that date and should be treated as model projections,
        not current real-world sales.
        """
    )
