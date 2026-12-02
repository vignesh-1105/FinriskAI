# FINRISK AI - Backend (Module 1: Financial Data Processing)

**Full title:** An AI-Based System for Analyzing Financial Profiles and Providing Transparent Risk Assessments.

# What is FinRisk AI?

Most financial tools give you a score or a label like "fair" or "high
risk" without explaining why. FinRisk AI is a team project that aims to
explain a person's financial position in plain language.

You enter your income, expenses, loan payments, savings and credit
score. The system checks the inputs and calculates key figures such as
the expense ratio, debt-to-income ratio and how many months your
savings would last. The full project is designed so that AI agents then
explain the result, with every number traceable to a calculation.

# What this repository contains

The backend module: it validates the input and calculates the metrics,
and returns them as structured JSON through a small web API.

*My role:* "I built this backend module with input
validation, formulas, API and tests"

**Built with:** Python, FastAPI, Pydantic, pytest

1. Accepts a financial profile (income, expenses, loan payments, savings, credit score).
2. Validates the input and rejects bad values with clear error messages.
3. Calculates three financial metrics: expense ratio, debt-to-income ratio, savings coverage.
4. Returns everything as structured JSON.

It does **not** produce an AI analysis, a risk score or a final risk category. Those belong to Members 2 and 3.

## Folder structure

```
finrisk-ai-backend/
|-- main.py              FastAPI app and the 3 endpoints
|-- calculations.py      Pure Python formulas (no FastAPI inside)
|-- schemas.py           Pydantic models: input rules and response shapes
|-- requirements.txt     Python packages needed
|-- README.md            This file
|-- DEMO_GUIDE.md        Demo script, viva Q&A, file explanations
|-- .gitignore
|-- .env.example         Placeholder for settings (no secrets needed)
|-- tests/
    |-- test_calculations.py   Unit tests for the formulas
    |-- test_api.py            Tests for the endpoints
```

## Setup on Windows (PowerShell, VS Code)

Open the `finrisk-ai-backend` folder in VS Code, then open the terminal (`Ctrl + ~`). Make sure it is PowerShell.

```powershell
# 1. Create a virtual environment
python -m venv venv

# 2. Activate it (your prompt will start with (venv))
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
python -m pip install -r requirements.txt

# 4. Start the server
python -m uvicorn main:app --reload

# 5. Run the tests (open a SECOND terminal, activate venv again, then:)
python -m pytest -v

# 6. Stop the server: click in the server terminal and press Ctrl + C
```

### If something is not recognized

- **"python is not recognized"**: Install Python from https://www.python.org/downloads/ and tick **"Add python.exe to PATH"** in the installer. Close and reopen VS Code. Also try `py --version`; if that works, use `py` instead of `python` (for example `py -m venv venv`).
- **"pip is not recognized"**: Use `python -m pip ...` as shown above. It works even when `pip` is not on PATH.
- **"running scripts is disabled" when activating**: Run this once, then activate again:
  `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`
- **Port 8000 already in use**: Start on another port: `python -m uvicorn main:app --port 8001` (then use 8001 in the URLs).

## Using the API

The server runs at `http://127.0.0.1:8000`.

| Method | Path       | Purpose                                   |
|--------|------------|-------------------------------------------|
| GET    | `/`        | Short message identifying the application |
| GET    | `/health`  | Is the backend running?                   |
| POST   | `/analyze` | Validate input and calculate metrics      |
| GET    | `/docs`    | Automatic Swagger UI documentation        |

### Test in the browser (Swagger UI)

1. Start the server, then open http://127.0.0.1:8000/docs
2. Click **POST /analyze**, then **Try it out**.
3. Edit the request body (an example is pre-filled), then click **Execute**.
4. Read the result under **Server response**.

### Test from PowerShell

```powershell
$body = '{"monthly_income":50000,"monthly_expenses":20000,"monthly_loan_payments":8000,"savings":100000,"credit_score":750}'
Invoke-RestMethod -Uri http://127.0.0.1:8000/analyze -Method Post -ContentType "application/json" -Body $body | ConvertTo-Json -Depth 5
```

### Example: valid request and response

Request body:

```json
{
  "monthly_income": 50000,
  "monthly_expenses": 20000,
  "monthly_loan_payments": 8000,
  "savings": 100000,
  "credit_score": 750
}
```

Response (200 OK):

```json
{
  "success": true,
  "profile": {
    "monthly_income": 50000.0,
    "monthly_expenses": 20000.0,
    "monthly_loan_payments": 8000.0,
    "savings": 100000.0,
    "credit_score": 750
  },
  "metrics": {
    "expense_ratio": 40.0,
    "debt_to_income_ratio": 16.0,
    "savings_coverage_months": 5.0
  },
  "warnings": [],
  "message": "This module calculates financial metrics only. It does not independently determine the final financial risk category."
}
```

### Example: zero income

With `"monthly_income": 0` the income-based ratios are `null` and warnings explain why:

```json
{
  "success": true,
  "metrics": {
    "expense_ratio": null,
    "debt_to_income_ratio": null,
    "savings_coverage_months": 5.0
  },
  "warnings": [
    "Expense ratio could not be calculated because monthly income is zero (division by zero is undefined).",
    "Debt-to-income ratio could not be calculated because monthly income is zero (division by zero is undefined)."
  ]
}
```

(The real response also includes `profile` and `message`.)

### Example: invalid input (422)

Sending `"monthly_income": -5000` and `"credit_score": 950`:

```json
{
  "success": false,
  "error": "Invalid input. Please correct the fields listed in 'details'.",
  "details": [
    { "field": "monthly_income", "message": "Input should be greater than or equal to 0" },
    { "field": "credit_score", "message": "Input should be less than or equal to 900" }
  ]
}
```

## Validation rules

- All five fields are **required**. A missing field is rejected, never replaced with 0.
- `monthly_income`, `monthly_expenses`, `monthly_loan_payments`, `savings` must be numbers `>= 0`.
- `credit_score` must be a whole number from 300 to 900.
- NaN, Infinity and unknown extra fields are rejected.
- Expenses and loan payments are interpreted as **monthly** amounts.

## Formulas

- Expense ratio (%) = (monthly_expenses / monthly_income) x 100
- Debt-to-income ratio (%) = (monthly_loan_payments / monthly_income) x 100
- Savings coverage (months) = savings / monthly_expenses

Results are rounded to 2 decimal places (round half up).

## Limitations

- **Metrics only.** This module does not decide whether a profile is low, medium or high risk, and gives no financial advice.
- **Savings coverage is an estimate.** It shows how many months savings could cover the *stated* monthly expenses. It is not a guarantee of future financial security; income loss, inflation, emergencies and changing expenses are not modelled.
- **Snapshot only.** Results depend entirely on the numbers submitted; nothing is verified against real bank or credit-bureau data.
- **Zero income / zero expenses** produce `null` values with warnings instead of numbers.
- The credit score is validated (300-900) but not used in any calculation here; Member 3's risk engine can use it.
- Nothing is stored. No database, logging of financial values, or authentication is included.

## Future integration (Members 2, 3, 4)

The field names in `schemas.py` are the shared contract. Later, a small orchestrator (for example a new `POST /full-assessment` route or an `orchestrator.py`) can:

1. Validate input with `FinancialProfile` and calculate metrics with `calculate_all_metrics` (this module).
2. Pass the profile and metrics to Member 2's Financial Analyst Agent.
3. Pass the metrics (and the credit score) to Member 3's rule-based risk engine and Risk Analyst Agent.
4. Combine the outputs and return them to Member 4's dashboard.

The existing `POST /analyze` stays unchanged, so nothing here breaks when new modules are added.
