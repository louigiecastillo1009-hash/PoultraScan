export default function MarketReadyBar({ ready, total }) {
  if (total == null || total === 0) return <span className="text-xs text-muted">Not recorded</span>;

  return (
    <span className="text-[13px] tabular-nums text-ink">
      {ready ?? 0} of {total}
    </span>
  );
}
