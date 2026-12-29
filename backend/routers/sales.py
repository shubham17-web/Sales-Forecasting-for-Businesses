from fastapi import APIRouter

from backend.schemas.sales import SalesHistoryResponse, SalesSummaryResponse
from backend.services.sales_service import get_sales_history, get_sales_summary

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.get(
    "/history",
    response_model=SalesHistoryResponse,
    summary="Get historical monthly sales",
    description=(
        "Retrieve all available monthly sales observations from the historical dataset."
    ),
)
def sales_history():

    return get_sales_history()


@router.get(
    "/summary",
    response_model=SalesSummaryResponse,
    summary="Get historical sales summary",
    description=(
        "Calculate total, average, highest, and lowest sales "
        "for the historical dataset."
    ),
)
def sales_summary():

    return get_sales_summary()
