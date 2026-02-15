import { useState, useEffect } from "react";
import type { ColumnMapping, MappingField } from "../types";

const INVOICE_FIELDS: MappingField[] = [
  { key: "invoice_date", label: "Date" },
  { key: "invoice_amount", label: "Amount" },
  { key: "invoice_vendor", label: "Vendor" },
  { key: "invoice_reference", label: "Reference / Invoice #" },
];

const TRANSACTION_FIELDS: MappingField[] = [
  { key: "transaction_date", label: "Date" },
  { key: "transaction_amount", label: "Amount" },
  { key: "transaction_vendor", label: "Vendor" },
  { key: "transaction_reference", label: "Reference / Invoice #" },
];

function guessColumn(columns: string[], hints: string[]): string {
  const lower = columns.map((c) => c.toLowerCase());
  for (const hint of hints) {
    const idx = lower.findIndex((c) => c.includes(hint.toLowerCase()));
    if (idx >= 0) return columns[idx];
  }
  return "";
}

interface ColumnMapperProps {
  invoiceColumns: string[];
  transactionColumns: string[];
  onReconcile: (
    mapping: ColumnMapping,
    toleranceAmount: number,
    toleranceDays: number
  ) => void;
  loading: boolean;
}

export default function ColumnMapper({
  invoiceColumns,
  transactionColumns,
  onReconcile,
  loading,
}: ColumnMapperProps) {
  const [mapping, setMapping] = useState<ColumnMapping>({
    invoice_date: "",
    invoice_amount: "",
    invoice_vendor: "",
    invoice_reference: "",
    transaction_date: "",
    transaction_amount: "",
    transaction_vendor: "",
    transaction_reference: "",
  });
  const [toleranceAmount, setToleranceAmount] = useState(0.01);
  const [toleranceDays, setToleranceDays] = useState(5);

  // Auto-guess column mappings
  useEffect(() => {
    const guessed: ColumnMapping = {
      invoice_date: guessColumn(invoiceColumns, [
        "date",
        "invoice date",
        "inv date",
      ]),
      invoice_amount: guessColumn(invoiceColumns, [
        "amount",
        "total",
        "ytd",
        "sum",
      ]),
      invoice_vendor: guessColumn(invoiceColumns, [
        "vendor",
        "supplier",
        "company",
        "name",
      ]),
      invoice_reference: guessColumn(invoiceColumns, [
        "invoice",
        "reference",
        "ref",
        "invoice #",
        "inv #",
        "number",
        "vendor invoice",
      ]),
      transaction_date: guessColumn(transactionColumns, [
        "transaction date",
        "activity date",
        "date",
        "txn date",
      ]),
      transaction_amount: guessColumn(transactionColumns, [
        "ytd",
        "amount",
        "total",
        "transaction amount",
      ]),
      transaction_vendor: guessColumn(transactionColumns, [
        "vendor name",
        "vendor",
        "supplier",
        "payee",
      ]),
      transaction_reference: guessColumn(transactionColumns, [
        "vendor invoice",
        "invoice",
        "reference",
        "document reference",
        "check number",
      ]),
    };
    setMapping(guessed);
  }, [invoiceColumns, transactionColumns]);

  const handleChange = (key: string, value: string) => {
    setMapping((prev) => ({ ...prev, [key]: value }));
  };

  const handleSubmit = () => {
    onReconcile(mapping, toleranceAmount, toleranceDays);
  };

  const canReconcile =
    (mapping.invoice_amount ||
      mapping.invoice_date ||
      mapping.invoice_vendor) &&
    (mapping.transaction_amount ||
      mapping.transaction_date ||
      mapping.transaction_vendor);

  return (
    <div className="bg-white rounded-xl p-6 shadow-sm mb-5">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">
        Column Mapping
      </h2>
      <p className="text-sm text-muted mb-4">
        Map fields from your files to enable matching. The reconciler will use
        date, amount, and vendor to find matches.
      </p>

      <div className="grid grid-cols-2 gap-6">
        {/* Invoice columns */}
        <div>
          <h3 className="text-[15px] font-semibold text-muted mb-3">
            Invoice File Columns
          </h3>
          {INVOICE_FIELDS.map(({ key, label }) => (
            <div className="flex items-center gap-3 mb-3" key={key}>
              <label className="w-[140px] text-sm font-medium text-right shrink-0">
                {label}
              </label>
              <select
                value={mapping[key] || ""}
                onChange={(e) => handleChange(key, e.target.value)}
                className="flex-1 px-3 py-2 border border-border rounded-md text-sm bg-white cursor-pointer focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/10"
              >
                <option value="">-- not mapped --</option>
                {invoiceColumns.map((col) => (
                  <option key={col} value={col}>
                    {col}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </div>

        {/* Transaction columns */}
        <div>
          <h3 className="text-[15px] font-semibold text-muted mb-3">
            Transaction File Columns
          </h3>
          {TRANSACTION_FIELDS.map(({ key, label }) => (
            <div className="flex items-center gap-3 mb-3" key={key}>
              <label className="w-[140px] text-sm font-medium text-right shrink-0">
                {label}
              </label>
              <select
                value={mapping[key] || ""}
                onChange={(e) => handleChange(key, e.target.value)}
                className="flex-1 px-3 py-2 border border-border rounded-md text-sm bg-white cursor-pointer focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/10"
              >
                <option value="">-- not mapped --</option>
                {transactionColumns.map((col) => (
                  <option key={col} value={col}>
                    {col}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </div>
      </div>

      {/* Tolerance settings */}
      <div className="flex gap-6 mt-4 pt-4 border-t border-gray-100">
        <div>
          <label className="text-sm font-medium">Amount tolerance ($)</label>
          <input
            type="number"
            step="0.01"
            min="0"
            value={toleranceAmount}
            onChange={(e) =>
              setToleranceAmount(parseFloat(e.target.value) || 0)
            }
            className="w-20 px-2.5 py-1.5 border border-border rounded-md text-sm ml-2"
          />
        </div>
        <div>
          <label className="text-sm font-medium">Date tolerance (days)</label>
          <input
            type="number"
            step="1"
            min="0"
            value={toleranceDays}
            onChange={(e) =>
              setToleranceDays(parseInt(e.target.value) || 0)
            }
            className="w-20 px-2.5 py-1.5 border border-border rounded-md text-sm ml-2"
          />
        </div>
      </div>

      <div className="flex gap-3 mt-5">
        <button
          className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-primary text-white hover:bg-primary-dark transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          onClick={handleSubmit}
          disabled={!canReconcile || loading}
        >
          {loading ? "Running Reconciliation..." : "Run Reconciliation"}
        </button>
      </div>
    </div>
  );
}
