"""
calculations.py
---------------
Pure financial calculation functions for FINRISK AI (Module 1).

This file does NOT import FastAPI or Pydantic. It only uses plain Python,
so every function can be tested and reused on its own (for example, by
Member 2's or Member 3's code later).

Each ratio function returns a pair:
    (value, warning)
- value   : a float rounded to 2 decimals, or None if it cannot be calculated
- warning : a text explanation if value is None, otherwise None
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal
from typing import Optional

# Number of decimal places used when rounding results for display.
DECIMAL_PLACES = 2


def _round_for_display(value: float) -> float:
    """
    Round to 2 decimal places using "round half up" (0.125 -> 0.13).

    Python's built-in round() uses "banker's rounding" (0.125 -> 0.12),
    which surprises most people, so we use Decimal for predictable results.
    """
    quantizer = Decimal(1).scaleb(-DECIMAL_PLACES)  # Decimal("0.01")
    return float(Decimal(str(value)).quantize(quantizer, rounding=ROUND_HALF_UP))


def _check_non_negative_number(name: str, value: float) -> None:
    """Raise ValueError if `value` is not a finite, non-negative number."""
    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number.")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{name} must be a finite number.")
    if value < 0:
        raise ValueError(f"{name} cannot be negative.")


def calculate_expense_ratio(
    monthly_expenses: float, monthly_income: float
) -> tuple[Optional[float], Optional[str]]:
    """
    Expense ratio (%) = (monthly_expenses / monthly_income) * 100

    Shows what share of monthly income is spent on expenses.
    Returns (None, warning) when monthly income is zero.
    """
    _check_non_negative_number("monthly_expenses", monthly_expenses)
    _check_non_negative_number("monthly_income", monthly_income)

    if monthly_income == 0:
        return None, (
            "Expense ratio could not be calculated because monthly income is zero "
            "(division by zero is undefined)."
        )

    ratio = (monthly_expenses / monthly_income) * 100
    return _round_for_display(ratio), None


def calculate_debt_to_income_ratio(
    monthly_loan_payments: float, monthly_income: float
) -> tuple[Optional[float], Optional[str]]:
    """
    Debt-to-income ratio (%) = (monthly_loan_payments / monthly_income) * 100

    Shows what share of monthly income goes toward loan repayments.
    Returns (None, warning) when monthly income is zero.
    """
    _check_non_negative_number("monthly_loan_payments", monthly_loan_payments)
    _check_non_negative_number("monthly_income", monthly_income)

    if monthly_income == 0:
        return None, (
            "Debt-to-income ratio could not be calculated because monthly income "
            "is zero (division by zero is undefined)."
        )

    ratio = (monthly_loan_payments / monthly_income) * 100
    return _round_for_display(ratio), None


def calculate_savings_coverage_months(
    savings: float, monthly_expenses: float
) -> tuple[Optional[float], Optional[str]]:
    """
    Savings coverage (months) = savings / monthly_expenses

    Estimates how many months the current savings could cover the stated
    monthly expenses. It is NOT a guarantee of future financial security.
    Returns (None, warning) when monthly expenses are zero.
    """
    _check_non_negative_number("savings", savings)
    _check_non_negative_number("monthly_expenses", monthly_expenses)

    if monthly_expenses == 0:
        return None, (
            "Savings coverage is undefined because monthly expenses are zero "
            "(there is no monthly spending for savings to cover)."
        )

    months = savings / monthly_expenses
    return _round_for_display(months), None


def calculate_all_metrics(
    monthly_income: float,
    monthly_expenses: float,
    monthly_loan_payments: float,
    savings: float,
) -> dict:
    """
    Run all three calculations and collect the results.

    Returns a dictionary:
        {
            "expense_ratio": float | None,
            "debt_to_income_ratio": float | None,
            "savings_coverage_months": float | None,
            "warnings": [str, ...],
        }
    """
    expense_ratio, expense_warning = calculate_expense_ratio(
        monthly_expenses, monthly_income
    )
    dti_ratio, dti_warning = calculate_debt_to_income_ratio(
        monthly_loan_payments, monthly_income
    )
    coverage, coverage_warning = calculate_savings_coverage_months(
        savings, monthly_expenses
    )

    # Keep only the warnings that actually happened.
    warnings = [
        warning
        for warning in (expense_warning, dti_warning, coverage_warning)
        if warning is not None
    ]

    return {
        "expense_ratio": expense_ratio,
        "debt_to_income_ratio": dti_ratio,
        "savings_coverage_months": coverage,
        "warnings": warnings,
    }
