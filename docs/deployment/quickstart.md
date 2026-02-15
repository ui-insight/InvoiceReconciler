# Quick Start

## Prerequisites

- Python 3.11+
- Node.js 18+

## Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

API docs available at [http://localhost:8000/docs](http://localhost:8000/docs).

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) in your browser.

## Reconcile Your Files

1. Upload your invoice file (CSV, Excel, or PDF)
2. Upload your transaction detail report
3. Map columns between the two files (auto-guessing is provided)
4. Adjust amount and date tolerances if needed
5. Click **Run Reconciliation**
6. Review matched records, discrepancies, and unmatched items
7. Export results to Excel or CSV
