/**
 * API client for InvoiceReconciler backend.
 */

import type { ColumnMapping, ReconciliationResult, UploadResponse } from "../types";

const API_BASE = "/api";

export async function uploadFile(
  fileType: string,
  file: File,
  sheetName: string | null = null
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  if (sheetName) {
    formData.append("sheet_name", sheetName);
  }

  const res = await fetch(`${API_BASE}/upload/${fileType}`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function selectSheet(
  fileType: string,
  file: File,
  sheetName: string
): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("sheet_name", sheetName);

  const res = await fetch(`${API_BASE}/upload/${fileType}/select-sheet`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Sheet selection failed");
  }
  return res.json();
}

export async function runReconciliation(
  mapping: ColumnMapping,
  toleranceAmount: number = 0.01,
  toleranceDays: number = 5
): Promise<ReconciliationResult> {
  const res = await fetch(`${API_BASE}/reconcile`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      mapping,
      tolerance_amount: toleranceAmount,
      tolerance_days: toleranceDays,
    }),
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Reconciliation failed");
  }
  return res.json();
}

export async function exportResults(format: string = "xlsx"): Promise<void> {
  const res = await fetch(`${API_BASE}/export?format=${format}`);

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Export failed");
  }

  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download =
    format === "csv"
      ? "reconciliation_report.csv"
      : "reconciliation_report.xlsx";
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}
