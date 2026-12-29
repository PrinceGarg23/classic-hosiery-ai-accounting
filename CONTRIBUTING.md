# Contributing

This project is built in the open by Prince Garg with Chief as coding partner.

## Workflow

1. Never push directly to `main`. Work on a feature branch
   (`chief/<feature>` for Chief, `prince/<feature>` for Prince).
2. Open a pull request into `main` describing **what** was built, **why**,
   and **how it was tested**.
3. Merge only after Prince's review and explicit approval.

## Code conventions

- Backend: Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2.
  Layered architecture — routers call services, services call repositories,
  repositories are the only layer that talks to the database.
- Money is always `Decimal`, never `float`.
- Every module, class and public function carries a docstring.
- Type hints everywhere; `ruff` for linting and formatting.
- Tests live in `backend/tests/` and must pass before a PR is merged.
  CI (`.github/workflows/ci.yml`) runs backend pytest + ruff and the
  frontend build on every push/PR — keep it green.
- Centralised constants/themes/utils only: backend values in
  `backend/app/core/constants.py`, frontend tokens in
  `frontend/src/theme/` + `frontend/src/constants/`. No magic strings,
  numbers or hard-coded colours in components/services.
- New endpoints ship with tests in the same PR.

## Data rules

- Demo/seed data is **dummy data only**. Real business data, customer
  details, GSTINs of real parties, API keys and secrets never enter this
  repository. Configuration comes from environment variables (`.env`,
  git-ignored; see `.env.example`).
- Billing is GST-compliant ("pakka") only: every entry carries HSN codes,
  GST rates and CGST/SGST or IGST breakup.
