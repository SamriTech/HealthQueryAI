import React, { useState } from "react";
import { BarChart3, Download, Layers, History } from "lucide-react";
import ChartDisplay from "./ChartDisplay";
import TableDisplay from "./TableDisplay";

export default function AnalysisStage({ activeData }) {
  const [viewMode, setViewMode] = useState("chart");

  return (
    <section className="w-full md:w-[45%] bg-slate-900/60 flex flex-col">
      <header className="h-16 border-b border-slate-800 flex items-center justify-between px-6 bg-slate-950/80 backdrop-blur">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-500/15 text-blue-400 rounded-xl border border-blue-500/30">
            <BarChart3 size={18} />
          </div>
          <div>
            <span className="font-semibold text-xs uppercase tracking-[0.2em] text-slate-500">
              Analysis stage
            </span>
            <p className="text-[13px] text-slate-200">
              Visual summaries of your current query.
            </p>
          </div>
        </div>
        {activeData && (
          <div className="flex bg-slate-900/80 p-1 rounded-2xl border border-slate-700/80">
            {["chart", "table"].map((mode) => (
              <button
                key={mode}
                onClick={() => setViewMode(mode)}
                className={`px-3 py-1.5 rounded-xl text-[11px] font-semibold transition ${
                  viewMode === mode
                    ? "bg-slate-100 text-slate-900 shadow-sm"
                    : "text-slate-400 hover:text-slate-100"
                }`}
              >
                {mode.toUpperCase()}
              </button>
            ))}
          </div>
        )}
      </header>

      <div className="flex-1 overflow-y-auto p-5 md:p-7">
        {activeData ? (
          <div
            key={activeData.query || Date.now()}
            className="space-y-5 animate-in fade-in zoom-in duration-500"
          >
            <div className="bg-slate-950/80 border border-slate-800 rounded-3xl p-6 md:p-7 shadow-[0_18px_60px_rgba(15,23,42,0.9)]">
              <div className="flex justify-between items-start mb-6 gap-4">
                <div>
                  <h3 className="text-[11px] font-semibold text-blue-400 uppercase tracking-[0.25em] mb-1">
                    Visual analysis
                  </h3>
                  <h2 className="text-lg md:text-xl font-semibold text-slate-50">
                    {activeData.query}
                  </h2>
                </div>
                <button className="p-2 text-slate-400 hover:bg-slate-900 rounded-lg border border-slate-800 transition-colors">
                  <Download size={18} />
                </button>
              </div>
              <div className="h-[320px] md:h-[380px]">
                {viewMode === "chart" ? (
                  <ChartDisplay data={activeData} />
                ) : (
                  <TableDisplay data={activeData.data} />
                )}
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-950/80 border border-slate-800 rounded-2xl p-4 flex items-center gap-3">
                <div className="p-2 bg-emerald-500/10 text-emerald-400 rounded-xl border border-emerald-500/30">
                  <Layers size={18} />
                </div>
                <div>
                  <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-[0.2em]">
                    Records
                  </p>
                  <p className="text-sm font-semibold text-slate-50">
                    {activeData.data.length} entries
                  </p>
                </div>
              </div>
              <div className="bg-slate-950/80 border border-slate-800 rounded-2xl p-4 flex items-center gap-3">
                <div className="p-2 bg-violet-500/10 text-violet-400 rounded-xl border border-violet-500/30">
                  <History size={18} />
                </div>
                <div>
                  <p className="text-[10px] font-semibold text-slate-500 uppercase tracking-[0.2em]">
                    Type
                  </p>
                  <p className="text-sm font-semibold capitalize text-slate-50">
                    {activeData.suggested_chart || "Chart"}
                  </p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-center opacity-70">
            <div className="w-40 h-40 md:w-48 md:h-48 border-2 border-dashed border-slate-800 rounded-[2.5rem] flex items-center justify-center bg-slate-950/60">
              <BarChart3 size={56} className="text-slate-700" />
            </div>
            <p className="mt-5 text-sm font-medium text-slate-500">
              Analysis results will appear here after you run a query.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
