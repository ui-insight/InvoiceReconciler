/**
 * TypeScript type definitions for InvoiceReconciler.
 */

export interface UploadResponse {
  message: string;
  filename: string;
  columns: string[];
  row_count: number;
  sheets: string[] | null;
  selected_sheet: string | null;
  preview: Record<string, unknown>[];
}

export interface ColumnMapping {
  invoice_date: string;
  invoice_amount: string;
  invoice_vendor: string;
  invoice_reference: string;
  transaction_date: string;
  transaction_amount: string;
  transaction_vendor: string;
  transaction_reference: string;
  [key: string]: string;
}

export interface MatchResult {
  invoice_index: number;
  transaction_index: number;
  match_type: string;
  confidence: number;
  invoice_amount: number | null;
  transaction_amount: number | null;
  amount_difference: number;
  invoice_data: Record<string, unknown>;
  transaction_data: Record<string, unknown>;
}

export interface ReconciliationSummary {
  total_invoices: number;
  total_transactions: number;
  matched_count: number;
  discrepancy_count: number;
  unmatched_invoice_count: number;
  unmatched_transaction_count: number;
  total_invoice_amount: number | null;
  total_transaction_amount: number | null;
  matched_amount: number | null;
  discrepancy_amount: number | null;
  match_rate: number;
}

export interface ReconciliationResult {
  matched: MatchResult[];
  discrepancies: MatchResult[];
  unmatched_invoices: Record<string, unknown>[];
  unmatched_transactions: Record<string, unknown>[];
  summary: ReconciliationSummary;
}

export type FileType = "invoices" | "transactions";

export interface MappingField {
  key: string;
  label: string;
}
