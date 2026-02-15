# How to Contribute

InvoiceReconciler is developed by the [University of Idaho Office of Research and Economic Development](https://www.uidaho.edu/research) as part of the [NSF GRANTED](https://new.nsf.gov/funding/opportunities/granted) program.

Contributions are welcome! Here is how to get started.

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Git

### Clone and Install

```bash
git clone https://github.com/ui-insight/InvoiceReconciler.git
cd InvoiceReconciler

# Backend
cd backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"

# Frontend
cd ../frontend
npm install
```

### Run Development Servers

In two terminal windows:

```bash
# Terminal 1: Backend
cd backend
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

## Code Style

- **Python**: Follow PEP 8. Use `ruff` for linting (`ruff check .`).
- **TypeScript**: Follow the ESLint configuration. Run `npm run lint`.
- **Commits**: Use concise, descriptive commit messages.

## Submitting Changes

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Run linting and tests
5. Submit a pull request with a clear description of changes
