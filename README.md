# InvoiceReconciler

**Open-source invoice reconciliation tool** for matching invoices against transaction detail reports from financial systems.

InvoiceReconciler provides a guided three-step wizard — upload files, map columns, and view results — that makes it easy to reconcile invoice records with transaction reports. Built with a modern React + FastAPI stack, it supports CSV, Excel, and PDF file formats with smart column detection and configurable matching tolerances.

> **Full Documentation:** [ui-insight.github.io/InvoiceReconciler](https://ui-insight.github.io/InvoiceReconciler) — Architecture, deployment guides, and more.

## Features

- **3-Step Reconciliation Wizard** — Guided workflow: Upload Files, Map Columns, View Results
- **Multi-Format File Support** — CSV, Excel (.xlsx/.xls), TSV, and PDF with table extraction
- **Smart Column Detection** — Automatically guesses date, amount, vendor, and reference columns
- **Two-Pass Matching Algorithm** — Exact reference matching followed by fuzzy vendor + amount + date matching
- **Configurable Tolerances** — Adjust amount ($) and date (days) matching thresholds
- **Excel Sheet Selector** — Choose specific sheets from multi-sheet workbooks
- **Excel and CSV Export** — Full reconciliation reports with Summary, Matched, Discrepancies, and Unmatched sheets
- **Expandable Match Details** — Click to view full invoice and transaction data side-by-side
- **Summary Dashboard** — At-a-glance match rate, counts, and amounts

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, TypeScript, Tailwind CSS v4, Vite |
| Backend | FastAPI, Pydantic v2, pandas |
| File Parsing | openpyxl (Excel), pdfplumber (PDF), pandas (CSV/TSV) |
| Export | xlsxwriter (Excel), pandas (CSV) |
| Database | SQLite (dev), PostgreSQL (production) |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+

### Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

API docs available at http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### Reconcile Your Files

1. Upload your invoice file (CSV, Excel, or PDF)
2. Upload your transaction detail report
3. Review auto-detected column mappings (adjust if needed)
4. Set amount and date tolerances
5. Click **Run Reconciliation**
6. Review results across Matched, Discrepancies, and Unmatched tabs
7. Export to Excel or CSV

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture Overview](docs/architecture/overview.md) | System design, tech stack, reconciliation algorithm |
| [API Reference](docs/architecture/api-reference.md) | All REST endpoints with examples |
| [Quick Start](docs/deployment/quickstart.md) | Setup and installation guide |
| [Configuration Reference](docs/deployment/configuration.md) | All environment variables |
| [User Guide](docs/user-guide/getting-started.md) | How to use the reconciliation tool |
| [Contributing](docs/contributing/index.md) | How to contribute to the project |

## Reconciliation Algorithm

InvoiceReconciler uses a two-pass matching approach:

| Pass | Method | Weight |
|------|--------|--------|
| 1 | Exact reference/invoice number match | 100% confidence |
| 2 | Amount match (exact) | 40% |
| 2 | Amount match (close) | 20% |
| 2 | Date match (exact) | 30% |
| 2 | Date match (within tolerance) | 15% |
| 2 | Vendor name similarity (high) | 30% |
| 2 | Vendor name similarity (partial) | 15% |

A minimum composite score of 50% is required for a fuzzy match. Matched pairs with amount differences exceeding the tolerance are classified as discrepancies.

## Project Structure

```
InvoiceReconciler/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # FastAPI route handlers
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # Reconciler engine, file parser
│   │   ├── config.py        # Settings (env vars)
│   │   └── main.py          # FastAPI app entry point
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── api/             # API client module
│   │   ├── components/      # FileUpload, ColumnMapper, ReconciliationResults
│   │   ├── pages/           # Page-level components
│   │   ├── types/           # TypeScript interfaces
│   │   ├── App.tsx          # Main application component
│   │   └── main.tsx         # Entry point
│   ├── package.json
│   └── vite.config.ts
├── docs/                    # Full documentation (MkDocs Material)
├── docker-compose.yml       # PostgreSQL for dev/production
├── mkdocs.yml               # Documentation site config
└── LICENSE                  # GPL v3
```

## API Endpoints

RESTful endpoints organized by resource:

- **Health** — `GET /api/health`
- **Upload** — `POST /api/upload/{file_type}`, `POST /api/upload/{file_type}/select-sheet`
- **Data** — `GET /api/data/{file_type}`
- **Reconcile** — `POST /api/reconcile`
- **Export** — `GET /api/export?format=xlsx|csv`

Full interactive docs: http://localhost:8000/docs

## License

[GNU General Public License v3.0](LICENSE)

## Contributing

InvoiceReconciler is developed by the [University of Idaho Office of Research and Economic Development](https://www.uidaho.edu/research) as part of the [NSF GRANTED](https://new.nsf.gov/funding/opportunities/granted) program to democratize research administration tools for emerging research institutions.

Contributions welcome — see the [Contributing Guide](docs/contributing/index.md) or open an issue.
