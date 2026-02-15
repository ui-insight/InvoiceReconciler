# System Overview

InvoiceReconciler is a web application for reconciling invoice records against transaction detail reports. It uses a React frontend communicating with a FastAPI backend via a RESTful API.

## Architecture

```mermaid
graph LR
    A[React Frontend] -->|REST API| B[FastAPI Backend]
    B --> C[File Parser Service]
    B --> D[Reconciler Service]
    C --> E[pandas]
    C --> F[pdfplumber]
    D --> E
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19, TypeScript, Tailwind CSS v4, Vite |
| Backend | FastAPI, Pydantic v2, pandas |
| File Parsing | openpyxl (Excel), pdfplumber (PDF), pandas (CSV/TSV) |
| Export | xlsxwriter (Excel), pandas (CSV) |

## Workflow

The application follows a three-step wizard workflow:

1. **Upload Files** — Upload invoice and transaction files (CSV, Excel, PDF)
2. **Map Columns** — Map date, amount, vendor, and reference columns between the two files
3. **View Results** — Review matched records, discrepancies, and unmatched items; export to Excel or CSV

## Reconciliation Algorithm

The matching engine uses a two-pass approach:

### Pass 1: Reference Matching
If both files have a reference/invoice number column mapped, the engine first attempts exact (case-insensitive) matches on reference values.

### Pass 2: Fuzzy Matching
For remaining unmatched records, the engine scores potential matches using:

- **Amount similarity** (40% weight for exact match, 20% for close match)
- **Date proximity** (30% weight for same day, 15% for within tolerance)
- **Vendor name similarity** (30% weight for high overlap, 15% for partial)

A minimum composite score of 0.5 is required for a match. Matched pairs where the amount difference exceeds the tolerance are classified as discrepancies rather than matches.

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
│   │   ├── components/      # React components (FileUpload, ColumnMapper, Results)
│   │   ├── types/           # TypeScript interfaces
│   │   ├── App.tsx          # Main application component
│   │   └── main.tsx         # Entry point
│   └── package.json
├── docs/                    # MkDocs Material documentation
└── mkdocs.yml
```
