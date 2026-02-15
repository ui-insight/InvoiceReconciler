"""
Core reconciliation engine.
Matches invoice records against transaction records using configurable field mappings.

The reconciler uses a two-pass matching algorithm:
  1. Exact reference matching (invoice number / reference ID)
  2. Fuzzy matching on vendor + amount + date with configurable tolerances
"""

import re
from datetime import datetime, timedelta
from typing import Any, Optional

import pandas as pd
from dateutil import parser as date_parser


def reconcile(
    invoices: list[dict[str, Any]],
    transactions: list[dict[str, Any]],
    mapping: dict[str, str],
    tolerance_amount: float = 0.01,
    tolerance_days: int = 5,
) -> dict[str, Any]:
    """
    Reconcile invoices against transactions.

    Args:
        invoices: List of invoice row dicts.
        transactions: List of transaction row dicts.
        mapping: Column mapping with keys:
            invoice_date, invoice_amount, invoice_vendor, invoice_reference,
            transaction_date, transaction_amount, transaction_vendor,
            transaction_reference.
        tolerance_amount: Dollar amount tolerance for matching.
        tolerance_days: Number of days tolerance for date matching.

    Returns:
        Dictionary with matched, unmatched_invoices, unmatched_transactions,
        discrepancies, and summary.
    """
    inv_df = pd.DataFrame(invoices)
    txn_df = pd.DataFrame(transactions)

    # Extract mapped column names
    inv_date_col = mapping.get("invoice_date")
    inv_amount_col = mapping.get("invoice_amount")
    inv_vendor_col = mapping.get("invoice_vendor")
    inv_ref_col = mapping.get("invoice_reference")

    txn_date_col = mapping.get("transaction_date")
    txn_amount_col = mapping.get("transaction_amount")
    txn_vendor_col = mapping.get("transaction_vendor")
    txn_ref_col = mapping.get("transaction_reference")

    # Parse and normalize columns
    inv_df["_inv_date"] = (
        inv_df[inv_date_col].apply(_parse_date)
        if inv_date_col and inv_date_col in inv_df.columns
        else None
    )
    inv_df["_inv_amount"] = (
        inv_df[inv_amount_col].apply(_parse_amount)
        if inv_amount_col and inv_amount_col in inv_df.columns
        else None
    )
    inv_df["_inv_vendor"] = (
        inv_df[inv_vendor_col].apply(_normalize_vendor)
        if inv_vendor_col and inv_vendor_col in inv_df.columns
        else ""
    )

    txn_df["_txn_date"] = (
        txn_df[txn_date_col].apply(_parse_date)
        if txn_date_col and txn_date_col in txn_df.columns
        else None
    )
    txn_df["_txn_amount"] = (
        txn_df[txn_amount_col].apply(_parse_amount)
        if txn_amount_col and txn_amount_col in txn_df.columns
        else None
    )
    txn_df["_txn_vendor"] = (
        txn_df[txn_vendor_col].apply(_normalize_vendor)
        if txn_vendor_col and txn_vendor_col in txn_df.columns
        else ""
    )

    matched: list[dict[str, Any]] = []
    discrepancies: list[dict[str, Any]] = []
    inv_matched_idx: set[int] = set()
    txn_matched_idx: set[int] = set()

    # ── Pass 1: Exact reference matching ──────────────────────────────
    if inv_ref_col and txn_ref_col:
        if inv_ref_col in inv_df.columns and txn_ref_col in txn_df.columns:
            for i, inv_row in inv_df.iterrows():
                if i in inv_matched_idx:
                    continue
                inv_ref = str(inv_row.get(inv_ref_col, "")).strip()
                if not inv_ref:
                    continue

                for j, txn_row in txn_df.iterrows():
                    if j in txn_matched_idx:
                        continue
                    txn_ref = str(txn_row.get(txn_ref_col, "")).strip()
                    if inv_ref.lower() == txn_ref.lower():
                        match_entry = _build_match(
                            inv_row, txn_row, i, j,
                            "reference_exact", mapping, 1.0,
                        )
                        if match_entry.get("amount_difference", 0) > tolerance_amount:
                            discrepancies.append(match_entry)
                        else:
                            matched.append(match_entry)
                        inv_matched_idx.add(i)
                        txn_matched_idx.add(j)
                        break

    # ── Pass 2: Fuzzy matching on vendor + amount + date ──────────────
    for i, inv_row in inv_df.iterrows():
        if i in inv_matched_idx:
            continue

        inv_amount = inv_row.get("_inv_amount")
        inv_date = inv_row.get("_inv_date")
        inv_vendor = inv_row.get("_inv_vendor", "")

        best_match: Optional[tuple] = None
        best_score: float = 0

        for j, txn_row in txn_df.iterrows():
            if j in txn_matched_idx:
                continue

            txn_amount = txn_row.get("_txn_amount")
            txn_date = txn_row.get("_txn_date")
            txn_vendor = txn_row.get("_txn_vendor", "")

            score: float = 0
            reasons: list[str] = []

            # Amount match
            if inv_amount is not None and txn_amount is not None:
                amount_diff = abs(inv_amount - txn_amount)
                if amount_diff <= tolerance_amount:
                    score += 0.4
                    reasons.append("exact_amount")
                elif amount_diff <= tolerance_amount * 10:
                    score += 0.2
                    reasons.append("close_amount")

            # Date match
            if inv_date and txn_date:
                try:
                    day_diff = abs((inv_date - txn_date).days)
                    if day_diff == 0:
                        score += 0.3
                        reasons.append("exact_date")
                    elif day_diff <= tolerance_days:
                        score += 0.15
                        reasons.append("close_date")
                except (TypeError, ValueError):
                    pass

            # Vendor match
            if inv_vendor and txn_vendor:
                vendor_sim = _vendor_similarity(inv_vendor, txn_vendor)
                if vendor_sim >= 0.8:
                    score += 0.3
                    reasons.append("vendor_match")
                elif vendor_sim >= 0.5:
                    score += 0.15
                    reasons.append("partial_vendor")

            if score > best_score and score >= 0.5:
                best_score = score
                best_match = (j, txn_row, score, reasons)

        if best_match:
            j, txn_row, score, reasons = best_match
            match_entry = _build_match(
                inv_row, txn_row, i, j,
                "+".join(reasons), mapping, score,
            )

            amount_diff = match_entry.get("amount_difference", 0)
            if amount_diff > tolerance_amount:
                discrepancies.append(match_entry)
            else:
                matched.append(match_entry)

            inv_matched_idx.add(i)
            txn_matched_idx.add(j)

    # ── Collect unmatched records ─────────────────────────────────────
    unmatched_invoices: list[dict[str, Any]] = []
    for i, row in inv_df.iterrows():
        if i not in inv_matched_idx:
            entry = {
                k: _serialize(v)
                for k, v in row.to_dict().items()
                if not k.startswith("_")
            }
            entry["_row_index"] = int(i)
            unmatched_invoices.append(entry)

    unmatched_transactions: list[dict[str, Any]] = []
    for j, row in txn_df.iterrows():
        if j not in txn_matched_idx:
            entry = {
                k: _serialize(v)
                for k, v in row.to_dict().items()
                if not k.startswith("_")
            }
            entry["_row_index"] = int(j)
            unmatched_transactions.append(entry)

    # ── Build summary ─────────────────────────────────────────────────
    total_inv_amount = (
        inv_df["_inv_amount"].sum() if "_inv_amount" in inv_df else 0
    )
    total_txn_amount = (
        txn_df["_txn_amount"].sum() if "_txn_amount" in txn_df else 0
    )
    matched_amount = sum(m.get("invoice_amount", 0) or 0 for m in matched)
    discrepancy_amount = sum(
        abs(d.get("amount_difference", 0)) for d in discrepancies
    )

    summary = {
        "total_invoices": len(inv_df),
        "total_transactions": len(txn_df),
        "matched_count": len(matched),
        "discrepancy_count": len(discrepancies),
        "unmatched_invoice_count": len(unmatched_invoices),
        "unmatched_transaction_count": len(unmatched_transactions),
        "total_invoice_amount": _serialize(total_inv_amount),
        "total_transaction_amount": _serialize(total_txn_amount),
        "matched_amount": _serialize(matched_amount),
        "discrepancy_amount": _serialize(discrepancy_amount),
        "match_rate": (
            round(len(matched) / len(inv_df) * 100, 1)
            if len(inv_df) > 0
            else 0
        ),
    }

    return {
        "matched": matched,
        "unmatched_invoices": unmatched_invoices,
        "unmatched_transactions": unmatched_transactions,
        "discrepancies": discrepancies,
        "summary": summary,
    }


# ── Helper functions ──────────────────────────────────────────────────


def _build_match(
    inv_row: pd.Series,
    txn_row: pd.Series,
    inv_idx: int,
    txn_idx: int,
    match_type: str,
    mapping: dict[str, str],
    confidence: float,
) -> dict[str, Any]:
    """Build a match result dictionary from two matched rows."""
    inv_amount = inv_row.get("_inv_amount")
    txn_amount = txn_row.get("_txn_amount")
    amount_diff = abs((inv_amount or 0) - (txn_amount or 0))

    inv_data = {
        k: _serialize(v)
        for k, v in inv_row.to_dict().items()
        if not k.startswith("_")
    }
    txn_data = {
        k: _serialize(v)
        for k, v in txn_row.to_dict().items()
        if not k.startswith("_")
    }

    return {
        "invoice_index": int(inv_idx),
        "transaction_index": int(txn_idx),
        "match_type": match_type,
        "confidence": round(confidence, 2),
        "invoice_amount": _serialize(inv_amount),
        "transaction_amount": _serialize(txn_amount),
        "amount_difference": round(amount_diff, 2),
        "invoice_data": inv_data,
        "transaction_data": txn_data,
    }


def _parse_date(val: Any) -> Optional[datetime]:
    """Parse a value into a datetime, returning None on failure."""
    if val is None or val == "" or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, datetime):
        return val
    if isinstance(val, pd.Timestamp):
        return val.to_pydatetime()
    try:
        return date_parser.parse(str(val))
    except (ValueError, TypeError):
        return None


def _parse_amount(val: Any) -> Optional[float]:
    """Parse a value into a float dollar amount, returning None on failure."""
    if val is None or val == "" or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    try:
        cleaned = re.sub(r"[,$\s]", "", str(val))
        # Handle parenthetical negatives: (123.45) -> -123.45
        paren_match = re.match(r"^\((.+)\)$", cleaned)
        if paren_match:
            return -float(paren_match.group(1))
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def _normalize_vendor(val: Any) -> str:
    """Normalize vendor name for comparison."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    text = str(val).lower().strip()
    for suffix in [" inc", " llc", " ltd", " corp", " co", " company"]:
        text = text.replace(suffix, "")
    text = re.sub(r"[^a-z0-9\s]", "", text)
    return text.strip()


def _vendor_similarity(a: str, b: str) -> float:
    """Simple token-overlap (Jaccard) similarity for vendor names."""
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    tokens_a = set(a.split())
    tokens_b = set(b.split())
    if not tokens_a or not tokens_b:
        return 0.0
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(intersection) / len(union)


def _serialize(val: Any) -> Any:
    """Make a value JSON-serializable."""
    if val is None:
        return None
    if isinstance(val, (pd.Timestamp, datetime)):
        return val.isoformat()
    if isinstance(val, float):
        if pd.isna(val):
            return None
        return round(val, 2)
    if isinstance(val, (int, bool, str)):
        return val
    return str(val)
