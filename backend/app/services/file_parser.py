"""
File parsing utilities for invoices and transaction reports.
Supports CSV, TSV, Excel (.xlsx/.xls), and PDF files.
"""

import io
import re
from typing import Any, Optional

import pandas as pd
import pdfplumber


def parse_uploaded_file(
    file_bytes: bytes,
    filename: str,
    sheet_name: Optional[str] = None,
) -> dict[str, Any]:
    """
    Parse an uploaded file and return its data plus metadata.

    Returns:
        Dictionary with columns, data (list of row dicts), sheets,
        selected_sheet, row_count, and filename.
    """
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if ext in ("xlsx", "xls"):
        return _parse_excel(file_bytes, filename, sheet_name)
    elif ext == "csv":
        return _parse_csv(file_bytes, filename)
    elif ext == "tsv":
        return _parse_csv(file_bytes, filename, sep="\t")
    elif ext == "pdf":
        return _parse_pdf(file_bytes, filename)
    else:
        raise ValueError(f"Unsupported file format: .{ext}")


# ── Sanitization helpers ──────────────────────────────────────────────


def _sanitize_value(val: Any) -> Any:
    """Ensure a value is JSON-serializable (no NaN, Inf)."""
    if val is None:
        return None
    if isinstance(val, float):
        if pd.isna(val) or val != val:
            return None
        if val == float("inf") or val == float("-inf"):
            return None
        return val
    if isinstance(val, pd.Timestamp):
        return val.isoformat()
    return val


def _sanitize_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sanitize all values in a list of dicts for JSON serialization."""
    return [
        {k: _sanitize_value(v) for k, v in row.items()}
        for row in records
    ]


def _clean_excel_value(val: Any) -> Any:
    """Clean Excel formula-style strings like ='26' to plain values."""
    if isinstance(val, str):
        match = re.match(r'^="?(.*?)"?$', val)
        if match:
            return match.group(1)
    return val


# ── Format-specific parsers ───────────────────────────────────────────


def _parse_excel(
    file_bytes: bytes,
    filename: str,
    sheet_name: Optional[str] = None,
) -> dict[str, Any]:
    """Parse an Excel file (.xlsx / .xls)."""
    buf = io.BytesIO(file_bytes)
    xl = pd.ExcelFile(buf, engine="openpyxl")
    sheets = xl.sheet_names

    target_sheet = (
        sheet_name if sheet_name and sheet_name in sheets else sheets[0]
    )
    df = xl.parse(target_sheet)

    # Clean formula-style values
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].apply(_clean_excel_value)

    # Convert datetime columns to ISO strings for JSON serialization
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")

    df = df.where(pd.notnull(df), None)
    data = _sanitize_records(df.to_dict(orient="records"))

    return {
        "columns": list(df.columns),
        "data": data,
        "sheets": sheets,
        "selected_sheet": target_sheet,
        "row_count": len(df),
        "filename": filename,
    }


def _parse_csv(
    file_bytes: bytes,
    filename: str,
    sep: str = ",",
) -> dict[str, Any]:
    """Parse a CSV or TSV file."""
    buf = io.BytesIO(file_bytes)
    df = pd.read_csv(buf, sep=sep)

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")

    df = df.where(pd.notnull(df), None)

    return {
        "columns": list(df.columns),
        "data": _sanitize_records(df.to_dict(orient="records")),
        "sheets": None,
        "selected_sheet": None,
        "row_count": len(df),
        "filename": filename,
    }


def _parse_pdf(file_bytes: bytes, filename: str) -> dict[str, Any]:
    """Extract tables and text from PDF invoices."""
    buf = io.BytesIO(file_bytes)
    all_rows: list[list[Any]] = []
    columns: Optional[list[str]] = None

    with pdfplumber.open(buf) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            if tables:
                for table in tables:
                    if not table:
                        continue
                    if columns is None and table[0]:
                        columns = [
                            str(c).strip() if c else f"Column_{i}"
                            for i, c in enumerate(table[0])
                        ]
                        data_rows = table[1:]
                    else:
                        data_rows = table

                    for row in data_rows:
                        if row and any(cell for cell in row):
                            padded = row + [None] * (
                                len(columns or row) - len(row)
                            )
                            all_rows.append(padded[: len(columns or padded)])

        # If no tables found, extract text and try to parse line items
        if not all_rows:
            text_data = _extract_invoice_text(pdf)
            if text_data:
                text_data["filename"] = filename
                return text_data

    if not columns:
        if all_rows:
            max_cols = max(len(r) for r in all_rows)
            columns = [f"Column_{i}" for i in range(max_cols)]
        else:
            columns = ["Raw_Text"]
            buf.seek(0)
            with pdfplumber.open(buf) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        for line in text.split("\n"):
                            if line.strip():
                                all_rows.append([line.strip()])

    data: list[dict[str, Any]] = []
    for row in all_rows:
        row_dict: dict[str, Any] = {}
        for i, col in enumerate(columns):
            row_dict[col] = row[i] if i < len(row) else None
        data.append(row_dict)

    return {
        "columns": columns,
        "data": data,
        "sheets": None,
        "selected_sheet": None,
        "row_count": len(data),
        "filename": filename,
    }


def _extract_invoice_text(pdf: Any) -> Optional[dict[str, Any]]:
    """Try to extract structured invoice data from PDF text."""
    lines: list[str] = []
    for page in pdf.pages:
        text = page.extract_text()
        if text:
            lines.extend(text.split("\n"))

    if not lines:
        return None

    # Try to find common invoice fields
    invoice_data: dict[str, Any] = {
        "vendor": None,
        "invoice_number": None,
        "date": None,
        "total": None,
        "lines": [],
    }

    for line in lines:
        inv_match = re.search(
            r"invoice\s*#?\s*:?\s*([A-Z0-9\-]+)", line, re.IGNORECASE,
        )
        if inv_match:
            invoice_data["invoice_number"] = inv_match.group(1)

        date_match = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", line)
        if date_match and not invoice_data["date"]:
            invoice_data["date"] = date_match.group(1)

        total_match = re.search(
            r"total\s*:?\s*\$?([\d,]+\.?\d*)", line, re.IGNORECASE,
        )
        if total_match:
            invoice_data["total"] = total_match.group(1).replace(",", "")

    # Return as tabular data
    columns = ["Line", "Content"]
    data = [
        {"Line": i + 1, "Content": line.strip()}
        for i, line in enumerate(lines)
        if line.strip()
    ]

    return {
        "columns": columns,
        "data": data,
        "sheets": None,
        "selected_sheet": None,
        "row_count": len(data),
        "filename": None,
        "invoice_metadata": invoice_data,
    }
