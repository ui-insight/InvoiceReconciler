# Configuration Reference

All configuration is managed through environment variables. Copy `.env.example` to `.env` and adjust values as needed.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite+aiosqlite:///./invoice_reconciler.db` | Database connection string |
| `SECRET_KEY` | `change-me-in-production` | Secret key for token signing |
| `UPLOAD_DIR` | `./uploads` | Directory for temporary file uploads |
| `CORS_ORIGINS` | `["http://localhost:5173"]` | Allowed CORS origins (JSON array) |
| `DEV_MODE` | `true` | Enable development features |
| `DEFAULT_AMOUNT_TOLERANCE` | `0.01` | Default dollar amount tolerance for matching |
| `DEFAULT_DATE_TOLERANCE_DAYS` | `5` | Default number of days tolerance for date matching |

## PostgreSQL (Production)

For production, use PostgreSQL:

```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/invoice_reconciler
```

Install the PostgreSQL driver:

```bash
pip install -e ".[postgres]"
```

Or use the provided `docker-compose.yml`:

```bash
docker compose up -d
```
