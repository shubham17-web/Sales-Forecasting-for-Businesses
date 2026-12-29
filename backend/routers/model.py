from fastapi import APIRouter

from backend.schemas.model import (
    ModelEvaluationResponse,
    ModelInfoResponse,
)
from backend.services.model_service import (
    get_model_evaluation,
    get_model_info,
)

router = APIRouter(prefix="/model", tags=["Model"])


@router.get(
    "/info",
    response_model=ModelInfoResponse,
    summary="Get model metadata",
    description="Retrieve metadata for the selected trained model.",
)
def model_info():
    return get_model_info()


@router.get(
    "/evaluation",
    response_model=ModelEvaluationResponse,
    summary="Get model evaluation results",
    description="Retrieve evaluation metrics for all trained model candidates.",
)
def model_evaluation():
    return get_model_evaluation()
