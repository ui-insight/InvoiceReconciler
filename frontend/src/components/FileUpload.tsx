import { useRef, useState } from "react";
import { uploadFile, selectSheet } from "../api/reconciliation";
import type { UploadResponse } from "../types";

interface FileUploadProps {
  fileType: string;
  label: string;
  data: UploadResponse | null;
  onUploaded: (data: UploadResponse) => void;
}

export default function FileUpload({
  fileType,
  label,
  data,
  onUploaded,
}: FileUploadProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [rawFile, setRawFile] = useState<File | null>(null);

  const handleClick = () => inputRef.current?.click();

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);
    setRawFile(file);

    try {
      const result = await uploadFile(fileType, file);
      onUploaded(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  const handleSheetSelect = async (sheetName: string) => {
    if (!rawFile) return;
    setLoading(true);
    setError(null);

    try {
      const result = await selectSheet(fileType, rawFile, sheetName);
      onUploaded(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Sheet selection failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div
        className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-all ${
          data
            ? "border-success border-solid bg-green-50"
            : "border-gray-300 bg-surface-alt hover:border-primary hover:bg-blue-50"
        }`}
        onClick={handleClick}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".csv,.xlsx,.xls,.tsv,.pdf"
          onChange={handleFile}
          className="hidden"
        />
        {loading ? (
          <div className="text-center text-muted">
            <div className="inline-block w-8 h-8 border-3 border-border border-t-primary rounded-full animate-spin mb-3" />
            <p>Parsing file...</p>
          </div>
        ) : data ? (
          <>
            <div className="text-4xl mb-2">&#10003;</div>
            <p className="font-semibold text-success text-base">
              {data.filename}
            </p>
            <p className="text-sm text-muted mt-1">
              {data.row_count} rows &middot; {data.columns.length} columns
            </p>
          </>
        ) : (
          <>
            <div className="text-4xl mb-2">&#8683;</div>
            <p className="text-sm text-muted">
              <strong>{label}</strong>
            </p>
            <p className="text-sm text-muted">CSV, Excel, or PDF</p>
          </>
        )}
      </div>

      {error && (
        <div className="p-3 px-4 bg-red-50 border border-danger rounded-lg text-danger-dark text-sm mt-3">
          {error}
        </div>
      )}

      {data?.sheets && data.sheets.length > 1 && (
        <div className="mt-3 flex gap-2 flex-wrap justify-center">
          {data.sheets.map((s) => (
            <button
              key={s}
              className={`px-3 py-1 rounded-md border text-sm cursor-pointer transition-all ${
                s === data.selected_sheet
                  ? "bg-primary text-white border-primary"
                  : "bg-white border-border hover:bg-blue-50 hover:border-primary"
              }`}
              onClick={() => handleSheetSelect(s)}
            >
              {s}
            </button>
          ))}
        </div>
      )}

      {data?.preview && (
        <div className="mt-3 border border-border rounded-lg overflow-x-auto max-h-[200px]">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr>
                {data.columns.slice(0, 10).map((col) => (
                  <th
                    key={col}
                    className="bg-surface px-3 py-2 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0"
                  >
                    {col}
                  </th>
                ))}
                {data.columns.length > 10 && (
                  <th className="bg-surface px-3 py-2 text-left font-semibold whitespace-nowrap border-b-2 border-border sticky top-0">
                    ...
                  </th>
                )}
              </tr>
            </thead>
            <tbody>
              {data.preview.slice(0, 5).map((row, i) => (
                <tr key={i} className="hover:bg-gray-50">
                  {data.columns.slice(0, 10).map((col) => (
                    <td
                      key={col}
                      className="px-3 py-1.5 border-b border-gray-100 whitespace-nowrap max-w-[200px] overflow-hidden text-ellipsis"
                    >
                      {row[col] != null ? String(row[col]) : ""}
                    </td>
                  ))}
                  {data.columns.length > 10 && (
                    <td className="px-3 py-1.5 border-b border-gray-100">
                      ...
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
