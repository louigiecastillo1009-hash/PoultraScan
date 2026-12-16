import { MdOutlinePets } from 'react-icons/md';

import HealthScreeningPanel from './HealthScreeningPanel';
import { figuresOf } from './chickenFigures';
import { healthObservation, healthRecommendation } from '../../../utils/scanPresentation';

function Row({ label, children }) {
  if (children == null || children === '' || children === false) return null;
  return (
    <div className="grid grid-cols-[7.5rem_1fr] gap-x-3 py-1.5 text-[13px] sm:grid-cols-[9rem_1fr]">
      <dt className="text-muted">{label}</dt>
      <dd className="min-w-0 text-ink">{children}</dd>
    </div>
  );
}

// Everything behind "Show More" for one chicken, limited to what helps a farmer read the result: what was seen, what to do about
// readiness, why a figure is missing, a photo limitation that affects it, and the health details. Methods, models, providers, formulas, thresholds and confidence
// values are not shown here: they stay in the saved record (backend diagnostics and research documentation).
export default function ChickenDetails({ chicken }) {
  const f = figuresOf(chicken);
  const incomplete = chicken.assessment_completeness && !chicken.assessment_completeness.complete;
  const weightMissing = chicken.display_weight == null;
  const cutOff = chicken.visibility?.level === 'SUFFICIENT';

  return (
    <div className="flex flex-col gap-4">
      <dl className="divide-y divide-line empty:hidden">
        {/* The short reasons the table leaves out, once per chicken: what was seen, and what to do about readiness. */}
        <Row label="Health">{f.health.label}</Row>
        <Row label="Observation">{healthObservation(chicken)}</Row>
        <Row label="Recommendation">{healthRecommendation(chicken)}</Row>
        {/* Health already says what to do for a concern or a retake; the readiness line only adds what health does not (weight). */}
        <Row label="Market readiness">{f.health.key === 'clear' ? f.market.hint : null}</Row>
        {/* A missing figure says why, once: fat and oil depend on the weight, so one line covers all three. */}
        <Row label="Weight">{weightMissing ? chicken.weight_status?.reasons?.[0]?.message : null}</Row>
        <Row label="Oil">{!weightMissing && f.oil == null ? f.oilInfo.note : null}</Row>
        <Row label="Assessment">
          {incomplete && (
            <span className="text-xs text-warn">
              {chicken.assessment_completeness.action || 'Some measurements could not be completed for this chicken.'}
            </span>
          )}
        </Row>
        <Row label="Photo">
          {cutOff && (
            <span className="text-xs text-muted">
              Part of this chicken is cut off at the edge of the photo, so the estimate is less certain.
            </span>
          )}
        </Row>
        <Row label="Camera view">{chicken.perspective_note && <span className="text-xs text-muted">{chicken.perspective_note}</span>}</Row>
        <Row label="Breed">
          {chicken.breed && (
            <span className="inline-flex items-center gap-1.5">
              <MdOutlinePets className="text-muted" aria-hidden="true" />
              {chicken.breed}
            </span>
          )}
        </Row>
      </dl>

      {/* Only a real concern carries detail (what was seen, what to do). Healthy and Retake Photo need no narrative. */}
      {f.health.key === 'concern' && <HealthScreeningPanel screening={chicken.health_screening} compact />}

      {f.health.key === 'concern' && chicken.care_tips && (
        <div className="rounded-lg border border-line bg-cream-deep/50 p-3">
          <p className="text-xs font-semibold text-soft">Observed condition</p>
          <p className="mt-1 text-xs leading-relaxed text-soft">{chicken.care_tips}</p>
        </div>
      )}
    </div>
  );
}
