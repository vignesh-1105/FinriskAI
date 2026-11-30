# FINRISK AI Backend - Demo Guide (Member 1)

## 1. Demo script (about 4 minutes)

**Before you start (do this 10 minutes early):** open the project in VS Code, open a PowerShell terminal, and run:

```powershell
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload
```

Leave it running. Open http://127.0.0.1:8000/docs in the browser.

**Say this:**

> "My module is the foundation of FINRISK AI. It takes a person's financial details, validates them, and calculates three metrics: expense ratio, debt-to-income ratio and savings coverage. It deliberately does **not** decide the risk category or give AI advice. Those are Members 2 and 3's modules, and my backend gives them clean, validated numbers to work with."

Then follow the steps in section 3 (health, docs, valid request, invalid request, zero income). Finish with:

> "Everything is covered by 30 automated tests. The field names are fixed so Members 2, 3 and 4 can plug in without renaming anything."

## 2. Sample input and expected results

```json
{
  "monthly_income": 50000,
  "monthly_expenses": 20000,
  "monthly_loan_payments": 8000,
  "savings": 100000,
  "credit_score": 750
}
```

| Metric | Working | Result |
|---|---|---|
| Expense ratio | 20000 / 50000 x 100 | **40.00 %** |
| Debt-to-income ratio | 8000 / 50000 x 100 | **16.00 %** |
| Savings coverage | 100000 / 20000 | **5.00 months** |

Extra sample (high expenses): income 30000, expenses 45000, loans 12000, savings 60000, score 650 gives expense ratio **150.00 %**, DTI **40.00 %**, coverage **1.33 months**.

## 3. Demo steps

**A. Health endpoint**
1. In the browser open http://127.0.0.1:8000/health
2. Show: `{"status":"healthy","service":"FINRISK AI Backend"}`
3. Say: "This is a GET request; it just confirms the backend is alive."

**B. Automatic documentation**
1. Open http://127.0.0.1:8000/docs
2. Point out the three endpoints. Say: "FastAPI generated this page automatically from my code and Pydantic models, and I can test the API right here."

**C. Valid request**
1. Click **POST /analyze**, then **Try it out**.
2. Paste the sample input from section 2, click **Execute**.
3. Show the response: 40.0, 16.0, 5.0, empty `warnings`, and the message saying it calculates metrics only.

**D. Invalid request**
1. Change the body to:
   ```json
   {"monthly_income": -5000, "monthly_expenses": 20000, "monthly_loan_payments": 8000, "savings": 100000, "credit_score": 950}
   ```
2. Click **Execute**. Show the **422** response listing both `monthly_income` and `credit_score` with plain messages.
3. Say: "Bad data is rejected before any calculation. Missing fields are rejected too; they are never silently turned into zero."

**E. Zero monthly income**
1. Use the sample input but set `"monthly_income": 0`.
2. Execute. Show `expense_ratio` and `debt_to_income_ratio` as `null`, savings coverage still 5.0, and two warnings.
3. Say: "Dividing by zero would crash or give nonsense, so I return null with an explanation instead."

**Optional (30 seconds):** in a second terminal run `python -m pytest -v` and show 30 passed.

## 4. Viva questions and answers

1. **What is FastAPI?** A modern Python web framework for building APIs. It is fast, uses type hints, validates data automatically and generates documentation.
2. **Why FastAPI instead of Flask?** Built-in validation through Pydantic, automatic `/docs`, type-hint based code, and good performance. Flask needs extra libraries for these.
3. **What is Uvicorn?** The ASGI server that actually runs the FastAPI app and listens for HTTP requests.
4. **What is a REST API?** A way for programs to talk over HTTP using URLs (resources) and standard methods like GET and POST, usually exchanging JSON.
5. **GET vs POST?** GET reads data and sends no body (`/health`). POST sends data in the request body for the server to process (`/analyze`).
6. **Why is `/analyze` a POST?** It receives a financial profile (sensitive data in the body, not in the URL) and returns a computed result.
7. **What is JSON?** A lightweight text format of key-value pairs, readable by humans and understood by every language. It is how the frontend and backend exchange data.
8. **What is Pydantic?** A library that defines data models with types and rules, and automatically validates and converts incoming data.
9. **How do you validate input?** `FinancialProfile` in `schemas.py` uses `Field(ge=0)` for amounts and `Field(ge=300, le=900)` for credit score. Invalid data never reaches the calculation functions.
10. **What does a 422 status mean?** "Unprocessable Entity": the JSON was well formed but the values broke the rules. 200 means success.
11. **Why not replace missing values with zero?** It would hide mistakes and give wrong results. For example, missing income treated as 0 would look like a real zero-income person.
12. **Formula for expense ratio?** (monthly expenses / monthly income) x 100. It shows how much of income is spent.
13. **Debt-to-income ratio?** (monthly loan payments / monthly income) x 100. Lenders use it to judge repayment burden.
14. **Savings coverage?** Savings / monthly expenses: the estimated months savings could cover current expenses. It is not a guarantee of financial security.
15. **How do you handle zero income?** Income-based ratios return `null` plus a warning. Savings coverage does not need income, so it is still calculated.
16. **How do you handle zero expenses?** Savings coverage is undefined (no spending to cover), so it returns `null` with an explanation.
17. **Why keep `calculations.py` separate from `main.py`?** Separation of concerns: formulas can be tested and reused without a web server, and other members can import them.
18. **How did you test it?** With pytest: unit tests for formulas (normal, zero income, zero expenses, high expenses, negative values) and API tests with FastAPI's `TestClient` (health, root, valid, invalid, JSON structure). 30 tests pass.
19. **What is a unit test?** A small automated check of one function against a known expected result, so changes do not silently break things.
20. **How will other members integrate?** Through the shared Pydantic field names and an orchestrator that passes my validated metrics to Member 2's and Member 3's modules and sends the combined result to Member 4's dashboard. `/analyze` stays unchanged.
21. **Why `null` instead of 0 for an impossible ratio?** 0 is a real value (0% spent). `null` honestly means "not calculable".
22. **Why round half up?** Python's `round()` sends 0.125 to 0.12 (banker's rounding). Using Decimal half-up gives the 0.13 people expect.
23. **Where is error handling?** Pydantic rejects bad input, a custom handler in `main.py` turns errors into clear JSON, and the calculation functions raise `ValueError` for invalid numbers and return warnings for impossible ratios.

## 5. What each file does

- **`main.py`** The front door. Creates the FastAPI app, defines `GET /`, `GET /health`, `POST /analyze`, and a handler that formats validation errors. It receives a validated profile, calls the calculation function, and builds the response. It contains no formulas.
- **`calculations.py`** The brain. Three small functions (expense ratio, DTI, savings coverage) plus `calculate_all_metrics` that runs them all. Each returns `(value, warning)`. It handles zero income/expenses, rounds to 2 decimals, and imports nothing from FastAPI.
- **`schemas.py`** The rulebook. Pydantic models: `FinancialProfile` (input rules: no negatives, score 300-900, all fields required, no extra fields), `FinancialMetrics`, `AnalysisResponse`, `HealthResponse`, `RootResponse`, `ErrorResponse`. These field names are the contract with the other members.
- **`requirements.txt`** Packages to install: fastapi, uvicorn, pydantic, pytest, httpx (httpx is needed by the test client).
- **`README.md`** Setup, run, test instructions, examples, limitations.
- **`.gitignore`** Keeps `venv/`, caches and `.env` out of Git.
- **`.env.example`** A template for settings. This module needs no secrets.
- **`tests/test_calculations.py`** Tests formulas directly.
- **`tests/test_api.py`** Tests the endpoints through `TestClient`, without starting a server.

## 6. How the backend connects to the other modules

```
Member 4 (Frontend)  --POST-->  Orchestrator (later)
                                   |
        1. FinancialProfile validation + calculate_all_metrics   (Member 1 - done)
        2. profile + metrics  -->  Financial Analyst Agent        (Member 2)
        3. metrics + credit_score --> Risk engine + Risk Agent     (Member 3)
        4. combine results  -->  JSON back to the dashboard        (Member 4)
```

Practical steps when the team is ready:

- Member 2 and 3 each write a function that takes the profile and metrics and returns a dictionary or Pydantic model.
- Add a new route, e.g. `POST /full-assessment`, in `main.py` (or an `orchestrator.py`) that calls those functions in order, using `calculate_all_metrics` first.
- Member 4's frontend calls `/analyze` now and `/full-assessment` later, using the same field names.
- Because `/analyze` is not modified, the working demo never breaks.
- Later, add CORS (`CORSMiddleware`) so the browser frontend is allowed to call the API.

## 7. Requirements checklist (what was actually done and run)

Verification was done by running the code in my Linux environment with Python 3.13. I could not run it on Windows/PowerShell or in your VS Code, so please do the quick run in section 1 once before the demo.

| Requirement | Implemented | Verified |
|---|---|---|
| All project files in the requested structure | Yes | Files created |
| `GET /health` returns healthy JSON | Yes | Automated test + live server call |
| `GET /` identifies the app | Yes | Automated test + live server call |
| `POST /analyze` valid example gives 40.00 / 16.00 / 5.00 | Yes | Automated test + live server call |
| Negative values rejected | Yes | Automated tests |
| Credit score 300-900 enforced | Yes | Automated tests (299 and 901 rejected) |
| Missing fields rejected, not set to zero | Yes | Automated test |
| Non-numeric, NaN, unknown fields rejected | Yes | Automated tests |
| Zero income gives null ratios + warnings | Yes | Automated tests + live server call |
| Zero expenses gives null coverage + warning | Yes | Automated tests |
| Rounded to 2 decimals | Yes | Automated tests |
| No risk score or AI output fabricated | Yes | Asserted in a test |
| `/docs` Swagger page available | Yes | Live server returned HTTP 200 |
| pytest suite | Yes | **30 passed, 0 failed** |
| Windows PowerShell commands | Written in README | **Not run on Windows** |
| Browser clicking in Swagger | Not performed | Please try it yourself |

One test failure was found and fixed during verification: Python's `round(0.125, 2)` gives 0.12, so I changed the rounding to round-half-up. The tests then all passed.

A harmless warning appears when running tests (Starlette suggests a newer test client package). It does not affect results.
