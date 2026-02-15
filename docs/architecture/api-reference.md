# API Reference

All endpoints are prefixed with `/api`.

## Health

### `GET /api/health`

Returns application health status.

**Response:**
```json
{"status": "ok"}
```

## File Upload

### `POST /api/upload/{file_type}`

Upload an invoice or transaction file.

**Path Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `file_type` | string | `invoices` or `transactions` |

**Form Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | file | Yes | The file to upload |
| `sheet_name` | string | No | Specific sheet to parse (Excel only) |

**Response:** `UploadResponse` with columns, row_count, sheets, preview.

---

### `POST /api/upload/{file_type}/select-sheet`

Re-parse an Excel file with a different sheet selected.

**Form Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | file | Yes | The Excel file |
| `sheet_name` | string | Yes | Sheet name to select |

---

### `GET /api/data/{file_type}`

Get info about the currently uploaded data for a file type.

## Reconciliation

### `POST /api/reconcile`

Run reconciliation with column mapping and tolerances.

**Request Body:**

```json
{
  "mapping": {
    "invoice_date": "Date",
    "invoice_amount": "Amount",
    "invoice_vendor": "Vendor",
    "invoice_reference": "Invoice #",
    "transaction_date": "Transaction Date",
    "transaction_amount": "YTD",
    "transaction_vendor": "Vendor Name",
    "transaction_reference": "Vendor Invoice"
  },
  "tolerance_amount": 0.01,
  "tolerance_days": 5
}
```

**Response:** Full reconciliation result with matched, discrepancies, unmatched_invoices, unmatched_transactions, and summary.

## Export

### `GET /api/export`

Export reconciliation results.

**Query Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format` | string | `xlsx` | Export format: `xlsx` or `csv` |

**Response:** File download (Excel or CSV).
