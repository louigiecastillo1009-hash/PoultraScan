import { MdInfoOutline, MdWarningAmber } from 'react-icons/md';

import { Surface } from '../../../components/index';
import { statusInfo, TONE_CLASSES } from '../utils/scanStatus';

/**
 * Detected vs analyzed vs needs-rescan, with the reason per skipped chicken.
 * Renders nothing for legacy scans that carry no validation data.
 */
export default function ScanValidationSummary({ predictionData }) {
  const skipped = predictionData?.skipped_chickens ?? [];
  const total = predictionData?.total_detected;
  if (total == null) return null;
  const analyzed = predictionData.analyzed_count ?? predictionData.total_chickens ?? 0;

  return (
    <Surface padding="none" className="overflow-hidden">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2 px-5 py-4">
        <Stat label="Detected" value={total} />
        <Stat label="Analyzed" value={analyzed} />
        <Stat label="Need another scan" value={skipped.length} />
        {predictionData.weighed_count != null && (
          <Stat label="With a weight" value={predictionData.weighed_count} />
        )}
      </div>

      {skipped.length > 0 && (
        <ul className="divide-y divide-ink/10 border-t border-ink/10" aria-label="Chickens needing another scan">
          {skipped.map((chicken) => {
            const info = statusInfo(chicken.validation_status);
            return (
              <li key={chicken.detected_chicken_id} className="flex items-start gap-3 px-5 py-3 text-sm">
                <span
                  className={`mt-0.5 shrink-0 rounded px-1.5 py-0.5 text-[10px] font-bold ${TONE_CLASSES[info.tone].chip}`}
                >
                  {info.glyph} #{chicken.tracking_id} {info.label}
                </span>
                <span className="text-soft">
                  {chicken.reason} <span className="text-muted">No weight estimated.</span>
                </span>
              </li>
            );
          })}
        </ul>
      )}

      {skipped.length > 0 && (
        <p className="flex items-start gap-2 border-t border-ink/10 bg-warn-soft px-5 py-3 text-[12px] text-warn">
          <MdWarningAmber className="mt-0.5 shrink-0 text-base" aria-hidden="true" />
          Totals and averages below include only the {analyzed} analyzed{' '}
          {analyzed === 1 ? 'chicken' : 'chickens'}, not all {total} detected.
        </p>
      )}
      <p className="flex items-start gap-2 border-t border-ink/10 px-5 py-3 text-[11px] text-muted">
        <MdInfoOutline className="mt-0.5 shrink-0 text-sm" aria-hidden="true" />
        Detection confidence shows how sure the detector is that a chicken is present. It says nothing about weight accuracy.
      </p>
    </Surface>
  );
}

function Stat({ label, value }) {
  return (
    <div>
      <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">{label}</p>
      <p className="font-display text-[1.5rem] font-medium leading-none text-ink">{value}</p>
    </div>
  );
}
