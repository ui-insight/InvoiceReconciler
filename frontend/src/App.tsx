import { useState } from "react";
import FileUpload from "./components/FileUpload";
import ColumnMapper from "./components/ColumnMapper";
import ReconciliationResults from "./components/ReconciliationResults";
import { runReconciliation } from "./api/reconciliation";
import type { ColumnMapping, ReconciliationResult, UploadResponse } from "./types";

const STEPS = [
  { num: 1, label: "Upload Files" },
  { num: 2, label: "Map Columns" },
  { num: 3, label: "Results" },
];

export default function App() {
  const [step, setStep] = useState(1);
  const [invoiceData, setInvoiceData] = useState<UploadResponse | null>(null);
  const [transactionData, setTransactionData] = useState<UploadResponse | null>(null);
  const [result, setResult] = useState<ReconciliationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canProceedToMap = invoiceData && transactionData;
  const canProceedToResults = result != null;

  const handleReconcile = async (
    mapping: ColumnMapping,
    toleranceAmount: number,
    toleranceDays: number
  ) => {
    setLoading(true);
    setError(null);

    try {
      const res = await runReconciliation(mapping, toleranceAmount, toleranceDays);
      setResult(res);
      setStep(3);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reconciliation failed");
    } finally {
      setLoading(false);
    }
  };

  const getStepClasses = (num: number): string => {
    const base =
      "flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-sm font-medium cursor-pointer transition-all";
    if (num === step) return `${base} bg-primary text-white`;
    if (num < step) return `${base} bg-success text-white`;
    return `${base} bg-border text-muted`;
  };

  return (
    <div className="max-w-[1400px] mx-auto p-6">
      {/* Header */}
      <div className="flex items-center justify-between mb-8 pb-4 border-b-2 border-border">
        <h1 className="text-2xl font-semibold text-gray-800">
          Invoice Reconciliation
        </h1>
        <div className="flex gap-2 items-center">
          {STEPS.map((s, i) => (
            <div key={s.num} className="flex items-center gap-2">
              {i > 0 && <div className="w-6 h-0.5 bg-border" />}
              <div
                className={getStepClasses(s.num)}
                onClick={() => {
                  if (s.num === 1) setStep(1);
                  if (s.num === 2 && canProceedToMap) setStep(2);
                  if (s.num === 3 && canProceedToResults) setStep(3);
                }}
              >
                <span className="w-5.5 h-5.5 rounded-full flex items-center justify-center text-xs font-bold bg-white/30">
                  {s.num < step ? "\u2713" : s.num}
                </span>
                {s.label}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Error message */}
      {error && (
        <div className="p-3 px-4 bg-red-50 border border-danger rounded-lg text-danger-dark text-sm mb-4">
          {error}
        </div>
      )}

      {/* Step 1: Upload Files */}
      {step === 1 && (
        <>
          <div className="bg-white rounded-xl p-6 shadow-sm mb-5">
            <h2 className="text-lg font-semibold text-gray-800 mb-4">
              Upload Your Files
            </h2>
            <p className="text-sm text-muted mb-5">
              Upload the invoice file and the transaction detail report you want
              to reconcile. Supports CSV, Excel (.xlsx), and PDF formats.
            </p>
            <div className="grid grid-cols-2 gap-5">
              <FileUpload
                fileType="invoices"
                label="Upload Invoices"
                data={invoiceData}
                onUploaded={setInvoiceData}
              />
              <FileUpload
                fileType="transactions"
                label="Upload Transaction Report"
                data={transactionData}
                onUploaded={setTransactionData}
              />
            </div>
          </div>

          <div className="flex gap-3 mt-5 justify-end">
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-primary text-white hover:bg-primary-dark transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={!canProceedToMap}
              onClick={() => setStep(2)}
            >
              Next: Map Columns &rarr;
            </button>
          </div>
        </>
      )}

      {/* Step 2: Column Mapping */}
      {step === 2 && (
        <>
          <ColumnMapper
            invoiceColumns={invoiceData?.columns || []}
            transactionColumns={transactionData?.columns || []}
            onReconcile={handleReconcile}
            loading={loading}
          />

          <div className="flex gap-3 mt-5">
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-white text-muted border border-border hover:bg-surface transition-all"
              onClick={() => setStep(1)}
            >
              &larr; Back
            </button>
          </div>
        </>
      )}

      {/* Step 3: Results */}
      {step === 3 && result && (
        <>
          <ReconciliationResults result={result} />

          <div className="flex gap-3 mt-5">
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-white text-muted border border-border hover:bg-surface transition-all"
              onClick={() => setStep(2)}
            >
              &larr; Back to Mapping
            </button>
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-white text-muted border border-border hover:bg-surface transition-all"
              onClick={() => {
                setResult(null);
                setStep(1);
              }}
            >
              Start Over
            </button>
          </div>
        </>
      )}
    </div>
  );
}
