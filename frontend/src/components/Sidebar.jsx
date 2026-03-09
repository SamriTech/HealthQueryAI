import React from "react";
import { Sparkles, RefreshCw, MessageSquare } from "lucide-react";

export default function Sidebar({ messages, onReset }) {
  return (
    <aside className="hidden md:flex md:w-64 lg:w-72 bg-slate-950/80 border-r border-slate-800 text-slate-100 flex-col p-5 gap-4">
      <div className="flex items-center gap-3 px-1 mb-4">
        <div className="h-9 w-9 rounded-2xl bg-gradient-to-tr from-blue-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-blue-500/40">
          <Sparkles className="text-slate-950" size={20} />
        </div>
        <div>
          <h1 className="text-lg font-semibold tracking-tight">HealthAI</h1>
          <p className="text-[11px] text-slate-500">
            Ethiopia health insights, visualized.
          </p>
        </div>
      </div>

      <button
        onClick={onReset}
        className="flex items-center justify-center gap-2 w-full py-2.5 bg-blue-500 hover:bg-blue-400 text-sm font-semibold rounded-2xl transition-colors shadow-md shadow-blue-500/30"
      >
        <RefreshCw size={16} /> New conversation
      </button>

      <div className="flex-1 overflow-y-auto space-y-2 mt-2">
        <p className="text-[10px] uppercase tracking-[0.2em] text-slate-500 font-semibold px-1">
          Recent threads
        </p>
        {messages
          .filter((m) => m.role === "user")
          .slice(-6)
          .map((m, i) => (
            <div
              key={i}
              className="flex items-center gap-2 px-3 py-2 text-[13px] text-slate-300 hover:bg-slate-900 rounded-xl cursor-pointer truncate border border-transparent hover:border-slate-700/80 transition"
              title={m.text}
            >
              <div className="h-6 w-6 rounded-full bg-slate-900 flex items-center justify-center shrink-0">
                <MessageSquare size={13} className="text-slate-400" />
              </div>
              <span className="truncate">{m.text}</span>
            </div>
          ))}
        {messages.filter((m) => m.role === "user").length === 0 && (
          <p className="text-[12px] text-slate-600 px-1 pt-1">
            Your recent questions will appear here for quick access.
          </p>
        )}
      </div>
    </aside>
  );
}
