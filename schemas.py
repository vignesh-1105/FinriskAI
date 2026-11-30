"""
schemas.py
----------
Pydantic models that define the shape of the data going into and out of
the API. Pydantic checks every incoming value automatically and produces
clear error messages when something is wrong.

Field names here are the "contract" shared with the other team members.
Please do not rename them without telling the team.
"""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class FinancialProfile(BaseModel):
    """The financial information a user submits for analysis."""

    # Reject unexpected extra fields (e.g. a typo like "monthly_incme").
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "monthly_income": 50000,
                "monthly_expenses": 20000,
                "monthly_loan_payments": 8000,
                "savings": 100000,
                "credit_score": 750,
            }
        },
    )

    # All fields are required (no defaults), so missing values are rejected
    # instead of being silently treated as zero.
    # ge=0 means "greater than or equal to 0". allow_inf_nan=False blocks NaN/Infinity.
    monthly_income: float = Field(
        ..., ge=0, allow_inf_nan=False,
        description="Total monthly income. Must be 0 or more.",
    )
    monthly_expenses: float = Field(
        ..., ge=0, allow_inf_nan=False,
        description="Total monthly expenses. Must be 0 or more.",
    )
    monthly_loan_payments: float = Field(
        ..., ge=0, allow_inf_nan=False,
        description="Total monthly loan/EMI payments. Must be 0 or more.",
    )
    savings: float = Field(
        ..., ge=0, allow_inf_nan=False,
        description="Total available savings. Must be 0 or more.",
    )
    credit_score: int = Field(
        ..., ge=300, le=900,
        description="Credit score between 300 and 900 (Indian credit score range).",
    )


class FinancialMetrics(BaseModel):
    """Calculated metrics. A value is null (None) when it cannot be calculated."""

    expense_ratio: Optional[float] = Field(
        None, description="Monthly expenses as a percentage of monthly income."
    )
    debt_to_income_ratio: Optional[float] = Field(
        None, description="Monthly loan payments as a percentage of monthly income."
    )
    savings_coverage_months: Optional[float] = Field(
        None,
        description=(
            "Estimated number of months savings could cover the stated monthly "
            "expenses. Not a guarantee of future financial security."
        ),
    )


class AnalysisResponse(BaseModel):
    """Response returned by POST /analyze."""

    success: bool
    profile: FinancialProfile
    metrics: FinancialMetrics
    warnings: list[str]
    message: str


class HealthResponse(BaseModel):
    """Response returned by GET /health."""

    status: str
    service: str


class RootResponse(BaseModel):
    """Response returned by GET /."""

    message: str
    docs_url: str


class ValidationErrorItem(BaseModel):
    """One validation problem, tied to a specific field."""

    field: str
    message: str


class ErrorResponse(BaseModel):
    """Response returned when the submitted input is invalid (HTTP 422)."""

    success: bool
    error: str
    details: list[ValidationErrorItem]
