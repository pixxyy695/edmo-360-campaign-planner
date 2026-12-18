import { Loader2 } from "lucide-react";
import { STATUS_LABELS } from "../api";

export const inputClass =
  "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 disabled:bg-slate-50 disabled:text-slate-500";

const buttonStyles = {
  primary: "bg-indigo-600 text-white hover:bg-indigo-700 disabled:bg-indigo-300",
  secondary: "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50 disabled:text-slate-400",
  subtle: "bg-indigo-50 text-indigo-700 hover:bg-indigo-100 disabled:text-indigo-300",
};

export function Button({ variant = "primary", busy = false, className = "", children, ...props }) {
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-lg px-3.5 py-2 text-sm font-medium shadow-sm transition disabled:cursor-not-allowed ${buttonStyles[variant]} ${className}`}
      disabled={busy || props.disabled}
      {...props}
    >
      {busy && <Loader2 className="h-4 w-4 animate-spin" />}
      {children}
    </button>
  );
}

export function Field({ label, hint, error, children, className = "" }) {
  return (
    <label className={`block ${className}`}>
      <span className="text-sm font-medium text-slate-800">{label}</span>
      {hint ? <span className="mt-0.5 block text-xs text-slate-500">{hint}</span> : null}
      <div className="mt-1.5">{children}</div>
      {error ? <span className="mt-1 block text-sm text-rose-700">{error}</span> : null}
    </label>
  );
}

export function Banner({ tone = "info", children }) {
  const tones = {
    info: "border-indigo-200 bg-indigo-50 text-indigo-900",
    error: "border-rose-200 bg-rose-50 text-rose-800",
    success: "border-emerald-200 bg-emerald-50 text-emerald-800",
    warning: "border-amber-200 bg-amber-50 text-amber-900",
  };
  return <div className={`rounded-lg border px-3 py-2 text-sm ${tones[tone]}`}>{children}</div>;
}

export function StatusBadge({ status }) {
  const styles = {
    draft: "bg-slate-100 text-slate-700",
    recommended: "bg-indigo-50 text-indigo-700",
    plan_approved: "bg-violet-50 text-violet-700",
    drafts_ready: "bg-amber-50 text-amber-800",
    launched: "bg-emerald-50 text-emerald-700",
    approved: "bg-emerald-50 text-emerald-700",
  };
  return (
    <span className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${styles[status] || styles.draft}`}>
      {STATUS_LABELS[status] || status}
    </span>
  );
}

export function Card({ className = "", children }) {
  return <section className={`rounded-xl border border-slate-200 bg-white p-5 shadow-sm ${className}`}>{children}</section>;
}
