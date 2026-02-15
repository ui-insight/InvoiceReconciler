import { useState } from "react";
import { exportResults } from "../api/reconciliation";
import type { MatchResult, ReconciliationResult, ReconciliationSummary } from "../types";

function formatMoney(val: number | null | undefined): string {
  if (val == null) return "--";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(val);
}

function SummaryCards({ summary }: { summary: ReconciliationSummary }) {
  const cards = [
    { label: "Invoices", value: summary.total_invoices, color: "text-primary" },
    { label: "Transactions", value: summary.total_transactions, color: "text-primary" },
    { label: "Matched", value: summary.matched_count, color: "text-success" },
    { label: "Discrepancies", value: summary.discrepancy_count, color: "text-warning" },
    { label: "Unmatched Inv.", value: summary.unmatched_invoice_count, color: "text-danger" },
    { label: "Unmatched Txn.", value: summary.unmatched_transaction_count, color: "text-danger" },
    { label: "Match Rate", value: `${summary.match_rate}%`, color: "text-success" },
  ];

  return (
    <div className="grid grid-cols-[repeat(auto-fit,minmax(180px,1fr))] gap-4 mb-6">
      {cards.map((card) => (
        <div
          key={card.label}
          className="bg-white rounded-xl p-4 shadow-sm text-center"
        >
          <div className="text-xs font-semibold uppercase tracking-wide text-muted mb-1.5">
            {card.label}
          </div>
          <div className={`text-3xl font-bold ${card.color}`}>
            {card.value}
          </div>
        </div>
      ))}
    </div>
  );
}

function MatchTable({
  items,
  type,
}: {
  items: MatchResult[] | Record<string, unknown>[];
  type: string;
}) {
  const [expandedRow, setExpandedRow] = useState<number | null>(null);

  if (!items || items.length === 0) {
    return (
      <div className="text-center py-10 text-gray-300">
        <p className="text-base">No {type} items</p>
      </div>
    );
  }

  if (type === "matched" || type === "discrepancy") {
    const matchItems = items as MatchResult[];
    return (
      <div className="border border-border rounded-lg overflow-x-auto max-h-[500px] overflow-y-auto">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr>
              {["#", "Match Type", "Confidence", "Invoice Amount", "Transaction Amount", "Difference", "Details"].map(
                (h) => (
                  <th
                    key={h}
                    className="bg-surface px-3.5 py-2.5 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0 z-10"
                  >
                    {h}
                  </th>
                )
              )}
            </tr>
          </thead>
          <tbody>
            {matchItems.map((item, i) => (
              <tr key={i} className="group">
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  {i + 1}
                </td>
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  {item.match_type.replace(/_/g, " ")}
                </td>
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  <span className="inline-block w-15 h-1.5 bg-border rounded-sm overflow-hidden align-middle mr-1.5">
                    <span
                      className="block h-full rounded-sm bg-success"
                      style={{ width: `${item.confidence * 100}%` }}
                    />
                  </span>
                  {Math.round(item.confidence * 100)}%
                </td>
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  {formatMoney(item.invoice_amount)}
                </td>
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  {formatMoney(item.transaction_amount)}
                </td>
                <td
                  className={`px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50 ${
                    item.amount_difference > 0 ? "text-danger" : ""
                  }`}
                >
                  {formatMoney(item.amount_difference)}
                </td>
                <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap group-hover:bg-gray-50">
                  <button
                    className="px-2.5 py-0.5 text-xs rounded-md bg-white text-muted border border-border hover:bg-surface transition-all"
                    onClick={() =>
                      setExpandedRow(expandedRow === i ? null : i)
                    }
                  >
                    {expandedRow === i ? "Hide" : "View"}
                  </button>
                </td>
                {expandedRow === i && (
                  <td
                    colSpan={7}
                    className="bg-gray-50 p-3 text-xs text-muted"
                  >
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <h4 className="text-xs font-semibold text-gray-800 mb-1">
                          Invoice Data
                        </h4>
                        {Object.entries(item.invoice_data || {})
                          .filter(([, v]) => v != null && v !== "")
                          .slice(0, 12)
                          .map(([k, v]) => (
                            <div className="flex gap-1 text-xs" key={k}>
                              <span className="text-muted font-medium">
                                {k}:
                              </span>{" "}
                              {String(v)}
                            </div>
                          ))}
                      </div>
                      <div>
                        <h4 className="text-xs font-semibold text-gray-800 mb-1">
                          Transaction Data
                        </h4>
                        {Object.entries(item.transaction_data || {})
                          .filter(([, v]) => v != null && v !== "")
                          .slice(0, 12)
                          .map(([k, v]) => (
                            <div className="flex gap-1 text-xs" key={k}>
                              <span className="text-muted font-medium">
                                {k}:
                              </span>{" "}
                              {String(v)}
                            </div>
                          ))}
                      </div>
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  // Unmatched items - show raw data columns
  const unmatchedItems = items as Record<string, unknown>[];
  const columns =
    unmatchedItems.length > 0
      ? Object.keys(unmatchedItems[0]).filter((k) => k !== "_row_index")
      : [];
  const showCols = columns.slice(0, 8);

  return (
    <div className="border border-border rounded-lg overflow-x-auto max-h-[500px] overflow-y-auto">
      <table className="w-full border-collapse text-sm">
        <thead>
          <tr>
            <th className="bg-surface px-3.5 py-2.5 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0 z-10">
              #
            </th>
            {showCols.map((col) => (
              <th
                key={col}
                className="bg-surface px-3.5 py-2.5 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0 z-10"
              >
                {col}
              </th>
            ))}
            {columns.length > 8 && (
              <th className="bg-surface px-3.5 py-2.5 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0 z-10">
                ...
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          {unmatchedItems.map((item, i) => (
            <tr key={i} className="hover:bg-gray-50">
              <td className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap">
                {i + 1}
              </td>
              {showCols.map((col) => (
                <td
                  key={col}
                  className="px-3.5 py-2 border-b border-gray-100 whitespace-nowrap"
                >
                  {item[col] != null ? String(item[col]) : ""}
                </td>
              ))}
              {columns.length > 8 && (
                <td className="px-3.5 py-2 border-b border-gray-100">...</td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

interface ReconciliationResultsProps {
  result: ReconciliationResult;
}

export default function ReconciliationResults({
  result,
}: ReconciliationResultsProps) {
  const [activeTab, setActiveTab] = useState("matched");
  const [exporting, setExporting] = useState(false);

  const handleExport = async (format: string) => {
    setExporting(true);
    try {
      await exportResults(format);
    } catch (err) {
      alert("Export failed: " + (err instanceof Error ? err.message : String(err)));
    } finally {
      setExporting(false);
    }
  };

  const tabs = [
    { key: "matched", label: "Matched", count: result.matched?.length || 0 },
    {
      key: "discrepancy",
      label: "Discrepancies",
      count: result.discrepancies?.length || 0,
    },
    {
      key: "unmatched_inv",
      label: "Unmatched Invoices",
      count: result.unmatched_invoices?.length || 0,
    },
    {
      key: "unmatched_txn",
      label: "Unmatched Transactions",
      count: result.unmatched_transactions?.length || 0,
    },
  ];

  const getTabData = (): {
    items: MatchResult[] | Record<string, unknown>[];
    type: string;
  } => {
    switch (activeTab) {
      case "matched":
        return { items: result.matched, type: "matched" };
      case "discrepancy":
        return { items: result.discrepancies, type: "discrepancy" };
      case "unmatched_inv":
        return { items: result.unmatched_invoices, type: "unmatched" };
      case "unmatched_txn":
        return { items: result.unmatched_transactions, type: "unmatched" };
      default:
        return { items: [], type: "matched" };
    }
  };

  const { items, type } = getTabData();

  return (
    <div>
      <SummaryCards summary={result.summary} />

      <div className="bg-white rounded-xl p-6 shadow-sm mb-5">
        <div className="flex justify-between items-center mb-3">
          <h2 className="text-lg font-semibold text-gray-800">Results</h2>
          <div className="flex gap-3">
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-success text-white hover:bg-success-dark transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={() => handleExport("xlsx")}
              disabled={exporting}
            >
              {exporting ? "Exporting..." : "Export Excel"}
            </button>
            <button
              className="px-6 py-2.5 rounded-lg text-sm font-semibold bg-white text-muted border border-border hover:bg-surface transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={() => handleExport("csv")}
              disabled={exporting}
            >
              Export CSV
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex border-b-2 border-border mb-4">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              className={`px-5 py-2.5 text-sm font-medium cursor-pointer border-b-2 -mb-0.5 transition-all bg-transparent border-l-0 border-r-0 border-t-0 ${
                activeTab === tab.key
                  ? "text-primary border-b-primary font-semibold"
                  : "text-muted border-b-transparent hover:text-gray-800"
              }`}
              onClick={() => setActiveTab(tab.key)}
            >
              {tab.label}
              <span
                className={`inline-block px-2 py-0.5 rounded-full text-xs font-semibold ml-1.5 ${
                  activeTab === tab.key
                    ? "bg-primary text-white"
                    : "bg-border text-muted"
                }`}
              >
                {tab.count}
              </span>
            </button>
          ))}
        </div>

        <MatchTable items={items} type={type} />
      </div>
    </div>
  );
}
