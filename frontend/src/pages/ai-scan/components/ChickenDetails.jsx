import { MdOutlinePets } from 'react-icons/md';

import HealthScreeningPanel from './HealthScreeningPanel';
import MeasurementEditor from './MeasurementEditor';
import { estimateCaveats } from '../../../utils/scanPresentation';
import { figuresOf, weightNote } from './chickenFigures';

function Row({ label, children }) {
  if (children == null || children === '') return null;
  return (
    <div className="grid grid-cols-[7.5rem_1fr] gap-x-3 py-1.5 text-[13px] sm:grid-cols-[9rem_1fr]">
      <dt className="text-muted">{label}</dt>
      <dd className="min-w-0 text-ink">{children}</dd>
    </div>
  );
}

// Everything behind "Show More" for one chicken. Content is unchanged from the earlier card (weight source,
// estimate notes, market readiness, health details, measurements, research details); only the layout is.
export default function ChickenDetails({ chicken, onMeasurementSaved }) {
  const f = figuresOf(chicken);
  const prediction = chicken.weight_prediction_error;
  const isEstimateOfOil = f.fatInfo || f.oilInfo.kind === 'research' || f.oilInfo.kind === 'experimental';
  const urgent = chicken.market_status === 'URGENT_EXAMINATION_REQUIRED';

  return (
    <div className="flex flex-col gap-4">
      <dl className="divide-y divide-line">
        <Row label="Weight">
          {f.weight ?? 'Not available'}
          <span className="block text-xs text-muted">{weightNote(chicken)}</span>
          {chicken.weight_trace?.truncated_before_regression && (
            <span className="block text-xs text-muted">
              Estimate before rounding: {Number(chicken.weight_trace.validated_weight_kg).toFixed(2)} kg. Fat and oil use{' '}
              {Number(chicken.weight_trace.regression_input_kg).toFixed(1)} kg.
            </span>
          )}
          {chicken.weight_status?.hints?.[0] && (
            <span className="block text-xs text-muted">
              {chicken.weight_status.hints[0].message} {chicken.weight_status.hints[0].action}
            </span>
          )}
          {chicken.weight_source === 'user' && prediction && (
            <span className="block text-xs text-muted">
              Scanner estimate kept for comparison: {(prediction.regression ?? prediction.ai_visual)?.predicted_kg ?? 'not available'}
              {(prediction.regression ?? prediction.ai_visual)?.predicted_kg != null ? ' kg' : ''}.
            </span>
          )}
        </Row>
        <Row label="Estimated fat">
          {f.fatInfo && (
            <>
              {f.fat}
              <span className="block text-xs text-muted">{f.fatInfo.badge}</span>
            </>
          )}
        </Row>
        <Row label={f.oilMeasured ? 'Actual oil' : 'Estimated oil'}>
          {f.oil ?? (f.oilInfo.note || 'Shown once a weight is available.')}
          {f.oil && f.oilInfo.badge && <span className="block text-xs text-warn">{f.oilInfo.badge}</span>}
          {f.oil && f.oilInfo.note && <span className="block text-xs text-muted">{f.oilInfo.note}</span>}
        </Row>
        {isEstimateOfOil && (
          <Row label="Note">
            <span className="text-xs text-muted">
              Fat and oil are estimates of potential extraction results, not direct measurements.
            </span>
            {estimateCaveats(chicken).map((text) => (
              <span key={text} className="mt-1 block text-xs text-warn">{text}</span>
            ))}
          </Row>
        )}
        {chicken.assessment_completeness && !chicken.assessment_completeness.complete && (
          <Row label="Assessment">
            <span className="text-xs text-warn">
              {chicken.assessment_completeness.action || 'Some measurements could not be completed for this chicken.'}
            </span>
          </Row>
        )}
        {chicken.detection_basis === 'weak_detector_verified' && (
          <Row label="Detection">
            <span className="text-xs text-muted">
              The detector was unsure about this chicken, so it was confirmed with a separate chicken check.
            </span>
          </Row>
        )}
        {chicken.visibility?.level === 'SUFFICIENT' && (
          <Row label="Visibility">
            <span className="text-xs text-muted">
              Part of this chicken touches the edge of the photo, so the estimate uses only what is visible and is less certain.
              Outline measurements are not used for it.
            </span>
          </Row>
        )}
        {chicken.perspective_note && (
          <Row label="Camera view">
            <span className="text-xs text-muted">{chicken.perspective_note}</span>
          </Row>
        )}
        <Row label="Market">
          <span className={chicken.market_ready ? 'font-medium text-sage-dark' : urgent ? 'font-medium text-critical' : ''}>
            {chicken.market_ready_label}
          </span>
          {chicken.market_ready_note && <span className="block text-xs text-muted">{chicken.market_ready_note}</span>}
        </Row>
        {chicken.confidence != null && <Row label="AI confidence">{Math.round(chicken.confidence)}%</Row>}
        {chicken.breed && (
          <Row label="Breed">
            <span className="inline-flex items-center gap-1.5">
              <MdOutlinePets className="text-muted" aria-hidden="true" />
              {chicken.breed}
            </span>
          </Row>
        )}
      </dl>

      {f.health.key === 'unclear' && (chicken.cannot_assess_reason || chicken.reasoning) && (
        <p className="rounded-lg bg-cream-deep/70 px-3 py-2 text-xs text-soft">
          {chicken.cannot_assess_reason || chicken.reasoning}
        </p>
      )}
      {f.health.key !== 'unclear' && chicken.reasoning && <p className="text-[13px] text-soft">{chicken.reasoning}</p>}

      <HealthScreeningPanel screening={chicken.health_screening} showStatus={false} />

      {chicken.care_tips && (
        <div className="rounded-lg border border-line bg-cream-deep/50 p-3">
          <p className="text-xs font-semibold text-soft">Observed condition</p>
          <p className="mt-1 text-xs leading-relaxed text-soft">{chicken.care_tips}</p>
        </div>
      )}

      <MeasurementEditor chicken={chicken} onSaved={onMeasurementSaved} />
    </div>
  );
}
