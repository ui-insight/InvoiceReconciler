# InvoiceReconciler

**Open-source invoice reconciliation tool** for matching invoices against transaction reports.

InvoiceReconciler provides a guided three-step workflow — upload files, map columns, and view results — that makes it easy to reconcile invoice records with transaction detail reports from financial systems.

## Key Features

- **Multi-format file support** — CSV, Excel (.xlsx/.xls), TSV, and PDF
- **Smart column guessing** — Automatically detects date, amount, vendor, and reference columns
- **Two-pass matching algorithm** — Exact reference matching followed by fuzzy vendor + amount + date matching
- **Configurable tolerances** — Adjust amount and date matching thresholds
- **Excel and CSV export** — Download full reconciliation reports with summary, matched, discrepancies, and unmatched sheets
- **Sheet selection** — Choose specific sheets from multi-sheet Excel workbooks

## Quick Start

See the [Quick Start guide](deployment/quickstart.md) for setup instructions.

## Architecture

- **Backend**: FastAPI with Pydantic v2 schemas and pandas-based reconciliation engine
- **Frontend**: React 19 with TypeScript and Tailwind CSS v4
- **Build**: Vite for frontend bundling, pyproject.toml for backend packaging
