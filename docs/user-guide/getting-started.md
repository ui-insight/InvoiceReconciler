# Getting Started

InvoiceReconciler helps you match invoice records against transaction detail reports from your financial system.

## Supported File Formats

| Format | Extensions | Notes |
|--------|-----------|-------|
| Excel | `.xlsx`, `.xls` | Multi-sheet support with sheet selector |
| CSV | `.csv` | Comma-separated values |
| TSV | `.tsv` | Tab-separated values |
| PDF | `.pdf` | Table extraction with text fallback |

## Step 1: Upload Files

Upload two files:

- **Invoice file** — Your invoice records (vendor invoices, purchase orders, etc.)
- **Transaction report** — The transaction detail export from your financial system

The application will parse the file and show a preview of the detected columns and first few rows. For Excel files with multiple sheets, you can select which sheet to use.

## Step 2: Map Columns

The application will attempt to automatically detect which columns correspond to:

- **Date** — Invoice date or transaction date
- **Amount** — Dollar amount
- **Vendor** — Vendor or supplier name
- **Reference** — Invoice number or reference ID

Review and adjust the auto-detected mappings as needed. You can also configure:

- **Amount tolerance** — How much dollar amounts can differ and still be considered a match (default: $0.01)
- **Date tolerance** — How many days apart dates can be and still be considered a match (default: 5 days)

## Step 3: Review Results

After reconciliation, results are organized into four tabs:

- **Matched** — Records that matched between invoices and transactions
- **Discrepancies** — Records that matched on reference/vendor but have amount differences
- **Unmatched Invoices** — Invoice records with no matching transaction
- **Unmatched Transactions** — Transaction records with no matching invoice

Click **View** on any matched row to see the full invoice and transaction data side-by-side.

## Export

Click **Export Excel** or **Export CSV** to download the full reconciliation report. The Excel export includes separate sheets for Summary, Matched, Discrepancies, Unmatched Invoices, and Unmatched Transactions.
