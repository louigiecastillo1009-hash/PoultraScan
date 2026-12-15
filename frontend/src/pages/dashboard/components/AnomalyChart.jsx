import Surface from '../../../components/app/Surface';
import SectionHeading from '../../../components/app/SectionHeading';

const titleCase = (text) => text.charAt(0) + text.slice(1).toLowerCase();

// Not-healthy chickens by observed condition: a ranked bar list (counts), not a pie.
export default function AnomalyChart({ diseaseBreakdown = [], totalAnomalies = 0 }) {
  const rows = diseaseBreakdown.slice(0, 6);
  const max = Math.max(1, ...rows.map((row) => row.count));

  return (
    <Surface className="flex flex-col">
      <SectionHeading title="Not healthy by condition" />

      {totalAnomalies === 0 || rows.length === 0 ? (
        <p className="mt-4 text-[13px] text-muted">No unhealthy chickens in completed scans.</p>
      ) : (
        <ul className="mt-4 flex flex-col gap-3">
          {rows.map((row) => (
            <li key={row.disease}>
              <div className="flex items-baseline justify-between gap-3 text-[13px]">
                <span className="truncate text-ink">{titleCase(row.disease)}</span>
                <span className="font-semibold tabular-nums text-ink">
                  {row.count}
                  <span className="ml-1 font-normal text-muted">
                    ({Math.round((row.count / totalAnomalies) * 100)}%)
                  </span>
                </span>
              </div>
              <div className="mt-1 h-1.5 overflow-hidden rounded-full bg-cream-deep" aria-hidden="true">
                <div className="h-full rounded-full bg-critical/80" style={{ width: `${(row.count / max) * 100}%` }} />
              </div>
            </li>
          ))}
        </ul>
      )}
    </Surface>
  );
}
