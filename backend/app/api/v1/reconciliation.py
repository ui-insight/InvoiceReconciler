"""
Reconciliation API endpoints.
Handles file uploads, column mapping, reconciliation, and export.
"""

import io
from typing import Any, Optional

import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.schemas.reconciliation import ReconcileRequest
from app.schemas.upload import DataResponse, UploadResponse
from app.services.file_parser import parse_uploaded_file
from app.services.reconciler import reconcile

router = APIRouter()

# In-memory store for uploaded data (session-based for prototype)
_store: dict[str, Any] = {
    "invoices": None,
    "transactions": None,
    "reconciliation_result": None,
}


@router.post("/upload/{file_type}", response_model=UploadResponse)
async def upload_file(
    file_type: str,
    file: UploadFile = File(...),
    sheet_name: Optional[str] = Form(None),
):
    """
    Upload an invoice file or transaction report.

    file_type must be 'invoices' or 'transactions'.
    """
    if file_type not in ("invoices", "transactions"):
        raise HTTPException(400, "file_type must be 'invoices' or 'transactions'")

    contents = await file.read()
    try:
        parsed = parse_uploaded_file(contents, file.filename, sheet_name)
    except Exception as e:
        raise HTTPException(400, f"Failed to parse file: {str(e)}")

    _store[file_type] = parsed

    return UploadResponse(
        message=f"Uploaded {file_type} file successfully",
        filename=file.filename,
        columns=parsed["columns"],
        row_count=parsed["row_count"],
        sheets=parsed.get("sheets"),
        selected_sheet=parsed.get("selected_sheet"),
        preview=parsed["data"][:20],
    )


@router.post("/upload/{file_type}/select-sheet", response_model=UploadResponse)
async def select_sheet(
    file_type: str,
    file: UploadFile = File(...),
    sheet_name: str = Form(...),
):
    """Re-parse a file with a specific sheet selected."""
    if file_type not in ("invoices", "transactions"):
        raise HTTPException(400, "file_type must be 'invoices' or 'transactions'")

    contents = await file.read()
    try:
        parsed = parse_uploaded_file(contents, file.filename, sheet_name)
    except Exception as e:
        raise HTTPException(400, f"Failed to parse sheet: {str(e)}")

    _store[file_type] = parsed

    return UploadResponse(
        message=f"Selected sheet '{sheet_name}' for {file_type}",
        filename=file.filename,
        columns=parsed["columns"],
        row_count=parsed["row_count"],
        sheets=parsed.get("sheets"),
        selected_sheet=parsed.get("selected_sheet"),
        preview=parsed["data"][:20],
    )


@router.get("/data/{file_type}", response_model=DataResponse)
def get_data(file_type: str):
    """Get current uploaded data info."""
    if file_type not in ("invoices", "transactions"):
        raise HTTPException(400, "file_type must be 'invoices' or 'transactions'")

    data = _store.get(file_type)
    if not data:
        raise HTTPException(404, f"No {file_type} data uploaded yet")

    return DataResponse(
        filename=data["filename"],
        columns=data["columns"],
        row_count=data["row_count"],
        sheets=data.get("sheets"),
        selected_sheet=data.get("selected_sheet"),
        preview=data["data"][:20],
    )


@router.post("/reconcile")
async def run_reconciliation(body: ReconcileRequest):
    """
    Run reconciliation with the provided column mapping and tolerances.
    """
    if not _store.get("invoices"):
        raise HTTPException(400, "No invoice data uploaded")
    if not _store.get("transactions"):
        raise HTTPException(400, "No transaction data uploaded")

    mapping = body.mapping.model_dump()
    try:
        result = reconcile(
            invoices=_store["invoices"]["data"],
            transactions=_store["transactions"]["data"],
            mapping=mapping,
            tolerance_amount=body.tolerance_amount,
            tolerance_days=body.tolerance_days,
        )
    except Exception as e:
        raise HTTPException(500, f"Reconciliation error: {str(e)}")

    _store["reconciliation_result"] = result
    return result


@router.get("/export")
def export_results(format: str = "xlsx"):
    """Export reconciliation results as Excel or CSV."""
    result = _store.get("reconciliation_result")
    if not result:
        raise HTTPException(
            404, "No reconciliation results available. Run reconciliation first."
        )

    if format == "csv":
        return _export_csv(result)
    return _export_excel(result)


# ── Export helpers ─────────────────────────────────────────────────────


def _export_excel(result: dict[str, Any]) -> StreamingResponse:
    """Generate an Excel workbook from reconciliation results."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        # Summary sheet
        summary_df = pd.DataFrame([result["summary"]])
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

        # Matched sheet
        if result["matched"]:
            matched_rows = []
            for m in result["matched"]:
                row: dict[str, Any] = {
                    "Match Type": m["match_type"],
                    "Confidence": m["confidence"],
                    "Invoice Amount": m["invoice_amount"],
                    "Transaction Amount": m["transaction_amount"],
                    "Difference": m["amount_difference"],
                }
                for k, v in m.get("invoice_data", {}).items():
                    row[f"Inv_{k}"] = v
                for k, v in m.get("transaction_data", {}).items():
                    row[f"Txn_{k}"] = v
                matched_rows.append(row)
            pd.DataFrame(matched_rows).to_excel(
                writer, sheet_name="Matched", index=False,
            )

        # Discrepancies sheet
        if result["discrepancies"]:
            disc_rows = []
            for d in result["discrepancies"]:
                row = {
                    "Match Type": d["match_type"],
                    "Confidence": d["confidence"],
                    "Invoice Amount": d["invoice_amount"],
                    "Transaction Amount": d["transaction_amount"],
                    "Difference": d["amount_difference"],
                }
                for k, v in d.get("invoice_data", {}).items():
                    row[f"Inv_{k}"] = v
                for k, v in d.get("transaction_data", {}).items():
                    row[f"Txn_{k}"] = v
                disc_rows.append(row)
            pd.DataFrame(disc_rows).to_excel(
                writer, sheet_name="Discrepancies", index=False,
            )

        # Unmatched Invoices sheet
        if result["unmatched_invoices"]:
            df = pd.DataFrame(result["unmatched_invoices"])
            df.drop(columns=["_row_index"], errors="ignore").to_excel(
                writer, sheet_name="Unmatched Invoices", index=False,
            )

        # Unmatched Transactions sheet
        if result["unmatched_transactions"]:
            df = pd.DataFrame(result["unmatched_transactions"])
            df.drop(columns=["_row_index"], errors="ignore").to_excel(
                writer, sheet_name="Unmatched Transactions", index=False,
            )

        # Format the workbook
        workbook = writer.book
        header_fmt = workbook.add_format(
            {
                "bold": True,
                "bg_color": "#4472C4",
                "font_color": "#FFFFFF",
                "border": 1,
            }
        )
        money_fmt = workbook.add_format({"num_format": "$#,##0.00"})

        for ws_name in writer.sheets:
            ws = writer.sheets[ws_name]
            ws.set_column("A:Z", 18)

    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type=(
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ),
        headers={
            "Content-Disposition": (
                "attachment; filename=reconciliation_report.xlsx"
            )
        },
    )


def _export_csv(result: dict[str, Any]) -> StreamingResponse:
    """Generate a CSV export from reconciliation results."""
    all_rows: list[dict[str, Any]] = []

    for m in result["matched"]:
        row: dict[str, Any] = {
            "Status": "Matched",
            "Confidence": m["confidence"],
            "Invoice Amount": m["invoice_amount"],
            "Transaction Amount": m["transaction_amount"],
            "Difference": m["amount_difference"],
        }
        all_rows.append(row)

    for d in result["discrepancies"]:
        row = {
            "Status": "Discrepancy",
            "Confidence": d["confidence"],
            "Invoice Amount": d["invoice_amount"],
            "Transaction Amount": d["transaction_amount"],
            "Difference": d["amount_difference"],
        }
        all_rows.append(row)

    for u in result["unmatched_invoices"]:
        row = {"Status": "Unmatched Invoice"}
        row.update({k: v for k, v in u.items() if k != "_row_index"})
        all_rows.append(row)

    for u in result["unmatched_transactions"]:
        row = {"Status": "Unmatched Transaction"}
        row.update({k: v for k, v in u.items() if k != "_row_index"})
        all_rows.append(row)

    df = pd.DataFrame(all_rows)
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)

    return StreamingResponse(
        io.BytesIO(csv_buf.getvalue().encode()),
        media_type="text/csv",
        headers={
            "Content-Disposition": (
                "attachment; filename=reconciliation_report.csv"
            )
        },
    )
