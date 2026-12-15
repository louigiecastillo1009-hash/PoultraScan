import Surface from '../../../components/app/Surface';
import SectionHeading from '../../../components/app/SectionHeading';

// Healthy share per farm. Colour is paired with the number and a text band so it is never the only signal.
function band(percentage) {
  if (percentage >= 90) return { bar: 'bg-sage-dark', text: 'Good' };
  if (percentage >= 70) return { bar: 'bg-gold', text: 'Watch' };
  return { bar: 'bg-critical', text: 'Low' };
}

export default function FarmHealthChart({ farmHealthIndex = [] }) {
  return (
    <Surface className="flex flex-col">
      <SectionHeading title="Healthy chickens by farm" />

      {farmHealthIndex.length === 0 ? (
        <p className="mt-4 text-[13px] text-muted">No scans yet.</p>
      ) : (
        <ul className="mt-4 flex flex-col gap-3">
          {farmHealthIndex.map((farm) => {
            const percentage = Math.max(0, Math.min(100, Number(farm.health_percentage) || 0));
            const { bar, text } = band(percentage);
            return (
              <li key={farm.farm_id}>
                <div className="flex items-baseline justify-between gap-3 text-[13px]">
                  <span className="truncate text-ink">{farm.farm_name}</span>
                  <span className="shrink-0 font-semibold tabular-nums text-ink">
                    {percentage}%<span className="ml-1.5 text-xs font-normal text-muted">{text}</span>
                  </span>
                </div>
                <div
                  className="mt-1 h-1.5 overflow-hidden rounded-full bg-cream-deep"
                  role="img"
                  aria-label={`${farm.farm_name}: ${percentage}% healthy`}
                >
                  <div className={`h-full rounded-full ${bar}`} style={{ width: `${percentage}%` }} />
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </Surface>
  );
}
