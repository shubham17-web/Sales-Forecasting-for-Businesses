import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from ml.evaluate import evaluate_model
from ml.features import create_features
from ml.preprocessing import preprocess_data


def get_models():
    """Create candidate forecasting pipelines."""

    trend = Pipeline(
        [
            ("features", ColumnTransformer([("trend", "passthrough", ["time_index"])])),
            ("regressor", LinearRegression()),
        ]
    )

    cyclical = Pipeline(
        [
            (
                "features",
                ColumnTransformer(
                    [
                        (
                            "seasonal",
                            "passthrough",
                            ["time_index", "month_sin", "month_cos"],
                        )
                    ]
                ),
            ),
            ("regressor", LinearRegression()),
        ]
    )

    categorical = Pipeline(
        [
            (
                "features",
                ColumnTransformer(
                    [
                        ("trend", "passthrough", ["time_index"]),
                        (
                            "month",
                            OneHotEncoder(drop="first", handle_unknown="ignore"),
                            ["month"],
                        ),
                    ]
                ),
            ),
            ("regressor", LinearRegression()),
        ]
    )

    return {
        "Trend Regression": trend,
        "Cyclical Seasonal Regression": cyclical,
        "Categorical Seasonal Regression": categorical,
    }


def train_models():
    """Train, evaluate and select the best model."""

    # Step 1: Preprocess data
    monthly_sales = preprocess_data()

    # Step 2: Feature engineering
    featured_data = create_features(monthly_sales)

    X = featured_data.drop(columns=["date", "sales"])
    y = featured_data["sales"]

    # Step 3: Chronological split
    split_index = len(featured_data) - 12

    if split_index < 12:
        raise ValueError("Insufficient training data")

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    # Step 4: Initialize candidate models
    models = get_models()

    results = []

    # Step 5: Train and evaluate each model
    for name, model in models.items():
        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        metrics = evaluate_model(y_test, predictions)

        results.append({"Model": name, **metrics})

    # Step 6: Compare models using MAE
    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values("MAE").reset_index(drop=True)

    best_model_name = results_df.iloc[0]["Model"]

    best_model = models[best_model_name]

    # Step 7: Retrain on complete historical data
    best_model.fit(X, y)

    # Step 8: Store model metadata
    metadata = {
        "model_name": best_model_name,
        "start_date": str(featured_data["date"].min().date()),
        "last_date": str(featured_data["date"].max().date()),
        "training_samples": len(X_train),
        "testing_samples": len(X_test),
        "final_training_samples": len(X),
        "selection_metric": "MAE",
        "metrics": {
            key: (
                None
                if pd.isna(results_df.iloc[0][key])
                else float(results_df.iloc[0][key])
            )
            for key in ["MAE", "RMSE", "MAPE"]
        },
    }

    return best_model, metadata, results_df


if __name__ == "__main__":
    model, metadata, results = train_models()

    print("\nModel Evaluation Results:")
    print(results.to_string(index=False))

    print("\nBest Model:")
    print(metadata["model_name"])

    print("\nModel Metadata:")

    for key, value in metadata.items():
        print(f"{key}: {value}")
