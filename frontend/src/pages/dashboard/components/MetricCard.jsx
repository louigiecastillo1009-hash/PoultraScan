// One cell of the KPI strip: label, number, optional one-line caption. No icons or accent bars.
export default function MetricCard({ label, value, caption }) {
  return (
    <div className="min-w-0 rounded-xl border border-line bg-paper px-4 py-3.5 shadow-card">
      <p className="text-xs font-medium text-muted">{label}</p>
      <p className="mt-1 truncate text-2xl font-semibold leading-tight tracking-[-0.02em] text-ink tabular-nums">
        {value}
      </p>
      {caption && <p className="mt-0.5 truncate text-xs text-muted">{caption}</p>}
    </div>
  );
}
