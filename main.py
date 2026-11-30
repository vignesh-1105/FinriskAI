"""
main.py
-------
FastAPI application for FINRISK AI - Module 1 (Financial Data Processing
and Backend).

This module only validates input and calculates financial metrics.
It does NOT produce an AI analysis or a final risk category; those belong
to the other team members' modules.

Run with:  uvicorn main:app --reload
Docs at :  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from calculations import calculate_all_metrics
from schemas import (
    AnalysisResponse,
    ErrorResponse,
    FinancialMetrics,
    FinancialProfile,
    HealthResponse,
    RootResponse,
)

SERVICE_NAME = "FINRISK AI Backend"

ANALYSIS_MESSAGE = (
    "This module calculates financial metrics only. It does not independently "
    "determine the final financial risk category."
)

app = FastAPI(
    title="FINRISK AI Backend",
    description=(
        "Financial data processing backend for FINRISK AI: an AI-based system "
        "for analyzing financial profiles and providing transparent risk "
        "assessments. This module validates input and calculates the expense "
        "ratio, debt-to-income ratio and savings coverage."
    ),
    version="1.0.0",
)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Turn Pydantic's validation errors into simple, consistent JSON."""
    details = []
    for error in exc.errors():
        # "loc" looks like ("body", "credit_score"); the last part is the field name.
        location = [str(part) for part in error.get("loc", ()) if part != "body"]
        field = ".".join(location) if location else "request body"
        details.append({"field": field, "message": str(error.get("msg", "Invalid value."))})

    body = ErrorResponse(
        success=False,
        error="Invalid input. Please correct the fields listed in 'details'.",
        details=details,
    )
    return JSONResponse(status_code=422, content=body.model_dump())


@app.get("/", response_model=RootResponse, tags=["General"])
def read_root() -> RootResponse:
    """Short message identifying the application."""
    return RootResponse(
        message="Welcome to FINRISK AI - Financial Data Processing Backend",
        docs_url="/docs",
    )


@app.get("/health", response_model=HealthResponse, tags=["General"])
def health_check() -> HealthResponse:
    """Report whether the backend is running."""
    return HealthResponse(status="healthy", service=SERVICE_NAME)


@app.post("/analyze", response_model=AnalysisResponse, tags=["Analysis"])
def analyze_financial_profile(profile: FinancialProfile) -> AnalysisResponse:
    """
    Validate a financial profile and calculate:
    expense ratio, debt-to-income ratio and savings coverage (months).

    Ratios that cannot be calculated (for example, zero income) are returned
    as null together with an explanatory warning.
    """
    results = calculate_all_metrics(
        monthly_income=profile.monthly_income,
        monthly_expenses=profile.monthly_expenses,
        monthly_loan_payments=profile.monthly_loan_payments,
        savings=profile.savings,
    )

    return AnalysisResponse(
        success=True,
        profile=profile,
        metrics=FinancialMetrics(
            expense_ratio=results["expense_ratio"],
            debt_to_income_ratio=results["debt_to_income_ratio"],
            savings_coverage_months=results["savings_coverage_months"],
        ),
        warnings=results["warnings"],
        message=ANALYSIS_MESSAGE,
    )
