import React from "react";

export default function TableDisplay({ data }) {
  if (!data || data.length === 0) return null;

  // 1. Identify valid columns dynamically (excluding internal database IDs)
  const allKeys = Object.keys(data[0]);
  const displayColumns = allKeys.filter(
    (key) => !key.toLowerCase().includes("id") && key !== "session_id",
  );

  return (
    <div className="overflow-x-auto h-full">
      <table className="w-full text-xs md:text-[13px] text-left text-slate-100">
        <thead className="sticky top-0 bg-slate-950/90 backdrop-blur">
          <tr className="text-slate-400 border-b border-slate-800">
            {displayColumns.map((col) => (
              <th key={col} className="pb-3 px-2 capitalize whitespace-nowrap">
                {col.replace("_", " ")}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-800/80">
          {data.map((row, i) => (
            <tr
              key={i}
              className="hover:bg-slate-900/80 transition-colors even:bg-slate-950/40"
            >
              {displayColumns.map((col) => {
                const value = row[col];
                const isNumeric = typeof value === "number";

                return (
                  <td
                    key={col}
                    className={`py-3 px-2 align-middle ${
                      isNumeric
                        ? "text-right font-semibold text-blue-400"
                        : "font-medium text-slate-100"
                    }`}
                  >
                    {isNumeric ? value.toLocaleString() : String(value)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
