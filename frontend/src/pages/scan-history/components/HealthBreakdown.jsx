// Healthy / Not Healthy counts as text. A missing total says so; a legitimate zero stays a zero.
export default function HealthBreakdown({ healthy, diseased, total }) {
  if (total == null) return <span className="text-xs text-muted">Not recorded</span>;

  return (
    <span className="text-[13px] text-ink">
      {healthy ?? 0} healthy
      {diseased > 0 && <span className="font-semibold text-critical"> · {diseased} not healthy</span>}
    </span>
  );
}
