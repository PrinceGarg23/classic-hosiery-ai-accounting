# GitHub Actions CI (add karna baaki hai)

Chief ke GitHub App access ko `workflows` permission nahi hai, isliye
`.github/workflows/ci.yml` push nahi ho paya (403). Prince, tum ek minute me
add kar sakte ho: GitHub repo → Actions tab → "set up a workflow yourself"
→ file ka naam `ci.yml` → neeche wala poora content paste → commit
(`chief/phase-3` branch par ya main par).

```yaml
name: CI

on:
  push:
    branches: [main, "chief/**"]
  pull_request:

jobs:
  backend:
    name: Backend (pytest + ruff)
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: backend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: backend/requirements-dev.txt
      - name: Install dependencies
        run: pip install -r requirements-dev.txt
      - name: Lint (ruff check + format check)
        run: |
          ruff check .
          ruff format --check .
      - name: Tests
        run: pytest -q

  frontend:
    name: Frontend (build)
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: frontend
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: npm
          cache-dependency-path: frontend/package.json
      - name: Install dependencies
        run: npm install
      - name: Build
        run: npm run build
```
