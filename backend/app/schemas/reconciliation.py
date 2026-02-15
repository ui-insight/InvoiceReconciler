"""
Pydantic request/response schemas for reconciliation operations.
"""

from typing import Any, Optional

from pydantic import BaseModel, Field


class ColumnMapping(BaseModel):
    """Column mapping between invoice and transaction files."""

    invoice_date: str = ""
    invoice_amount: str = ""
    invoice_vendor: str = ""
    invoice_reference: str = ""
    transaction_date: str = ""
    transaction_amount: str = ""
    transaction_vendor: str = ""
    transaction_reference: str = ""


class ReconcileRequest(BaseModel):
    """Request body for running reconciliation."""

    mapping: ColumnMapping
    tolerance_amount: float = Field(
        default=0.01,
        ge=0,
        description="Dollar amount tolerance for matching",
    )
    tolerance_days: int = Field(
        default=5,
        ge=0,
        description="Number of days tolerance for date matching",
    )


class MatchResult(BaseModel):
    """A single matched pair of invoice and transaction records."""

    invoice_index: int
    transaction_index: int
    match_type: str
    confidence: float
    invoice_amount: Optional[float] = None
    transaction_amount: Optional[float] = None
    amount_difference: float = 0.0
    invoice_data: dict[str, Any] = {}
    transaction_data: dict[str, Any] = {}


class ReconciliationSummary(BaseModel):
    """Summary statistics for a reconciliation run."""

    total_invoices: int
    total_transactions: int
    matched_count: int
    discrepancy_count: int
    unmatched_invoice_count: int
    unmatched_transaction_count: int
    total_invoice_amount: Optional[float] = None
    total_transaction_amount: Optional[float] = None
    matched_amount: Optional[float] = None
    discrepancy_amount: Optional[float] = None
    match_rate: float = 0.0


class ReconcileResponse(BaseModel):
    """Full reconciliation result."""

    matched: list[MatchResult] = []
    discrepancies: list[MatchResult] = []
    unmatched_invoices: list[dict[str, Any]] = []
    unmatched_transactions: list[dict[str, Any]] = []
    summary: ReconciliationSummary
