from datetime import date

from pydantic import BaseModel, Field


class MonthlySales(BaseModel):
    date: date

    sales: float = Field(allow_inf_nan=False)


class SalesHistoryResponse(BaseModel):
    start_date: date

    end_date: date

    total_months: int = Field(gt=0)

    records: list[MonthlySales]


class SalesSummaryResponse(BaseModel):
    start_date: date

    end_date: date

    total_months: int = Field(gt=0)

    total_sales: float = Field(allow_inf_nan=False)

    average_monthly_sales: float = Field(allow_inf_nan=False)

    highest_monthly_sales: float = Field(allow_inf_nan=False)

    lowest_monthly_sales: float = Field(allow_inf_nan=False)

    highest_sales_month: date

    lowest_sales_month: date
