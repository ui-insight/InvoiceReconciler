"""
FastAPI application entry point for InvoiceReconciler.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    yield


app = FastAPI(
    title="InvoiceReconciler",
    description=(
        "Open-source invoice reconciliation tool for matching invoices "
        "against transaction reports."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
from app.api.v1 import health, reconciliation  # noqa: E402

app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(reconciliation.router, prefix="/api", tags=["Reconciliation"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
