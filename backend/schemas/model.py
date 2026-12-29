from datetime import date, datetime

from pydantic import BaseModel, Field


class EvaluationMetrics(BaseModel):
    MAE: float = Field(ge=0, allow_inf_nan=False)

    RMSE: float = Field(ge=0, allow_inf_nan=False)

    MAPE: float | None = Field(default=None, ge=0, allow_inf_nan=False)


class ModelInfoResponse(BaseModel):
    model_name: str

    model_version: str

    start_date: date

    last_date: date

    training_samples: int = Field(gt=0)

    testing_samples: int = Field(gt=0)

    final_training_samples: int = Field(gt=0)

    selection_metric: str

    metrics: EvaluationMetrics

    trained_at: datetime

    sklearn_version: str

    joblib_version: str


class ModelEvaluationRecord(EvaluationMetrics):
    Model: str


class ModelEvaluationResponse(BaseModel):
    best_model: str

    selection_metric: str

    results: list[ModelEvaluationRecord]
