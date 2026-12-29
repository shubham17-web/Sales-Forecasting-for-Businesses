import numpy as np
from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    mean_squared_error,
)


def evaluate_model(y_true, y_pred):
    """Calculate model performance metrics."""

    mae = mean_absolute_error(y_true, y_pred)

    rmse = np.sqrt(mean_squared_error(y_true, y_pred))

    # MAPE is undefined when actual sales are zero
    if np.any(np.asarray(y_true) == 0):
        mape = None
    else:
        mape = mean_absolute_percentage_error(y_true, y_pred) * 100

    return {
        "MAE": float(mae),
        "RMSE": float(rmse),
        "MAPE": float(mape) if mape is not None else None,
    }
