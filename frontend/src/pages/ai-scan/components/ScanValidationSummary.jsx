import { Notice } from '../../../components/index';
import { statusInfo } from '../utils/scanStatus';

/**
 * Only appears when some detected chickens could not be analyzed: says how many, and why for each.
 * When every detected chicken was analyzed there is nothing to add (the count is already in the results).
 */
export default function ScanValidationSummary({ predictionData }) {
  const skipped = predictionData?.skipped_chickens ?? [];
  const total = predictionData?.total_detected;
  if (total == null || skipped.length === 0) return null;
  const analyzed = predictionData.analyzed_count ?? predictionData.total_chickens ?? 0;

  return (
    <Notice tone="warning" title={`${skipped.length} of ${total} chickens need another scan.`}>
      <p>
        Totals include only the {analyzed} analyzed {analyzed === 1 ? 'chicken' : 'chickens'}.
      </p>
      <ul className="mt-1.5 space-y-0.5" aria-label="Chickens needing another scan">
        {skipped.map((chicken) => (
          <li key={chicken.detected_chicken_id}>
            <span className="font-semibold">
              #{chicken.tracking_id} {statusInfo(chicken.validation_status).label}:
            </span>{' '}
            {chicken.reason}
          </li>
        ))}
      </ul>
    </Notice>
  );
}
