import { useState } from 'react';
import {
  MdHealthAndSafety,
  MdInfoOutline,
  MdOutlinePets,
} from 'react-icons/md';

import { Button } from '../../../components/index';
import HealthScreeningPanel from './HealthScreeningPanel';
import MeasurementEditor from './MeasurementEditor';
import ResearchDetails from './ResearchDetails';
import { fatView, healthState, oilView, researchDetails, weightText } from '../../../utils/scanPresentation';

export default function ChickenCard({ chicken, onMeasurementSaved }) {
  const [isExpanded, setIsExpanded] = useState(false);
  // One authoritative health state (screening status wins over the legacy severity/healthy fields).
  const health = healthState(chicken);
  const isUncertain = chicken.assessable === false;
  const oil = oilView(chicken);
  const fat = fatView(chicken);
  const research = researchDetails(chicken);
  const hasExtraContent = Boolean(chicken.breed || chicken.care_tips || research);

  const healthTone =
    health.key === 'clear' ? 'bg-sage-soft text-sage-dark'
      : health.key === 'concern' ? 'bg-critical-soft text-critical'
        : 'bg-cream-deep text-muted';

  const weightIsUser = chicken.weight_source === 'user';
  // The backend picked this weight (services.weight_selection); the card only displays it.
  const weightIsScale = chicken.weight_source === 'scale';
  const weightIsMeasured = weightIsUser || weightIsScale;
  const weightValue =
    chicken.display_weight == null
      ? 'Enter weight'
      : `${weightIsMeasured ? '' : '~'}${weightText(chicken)}`;
  const oilWithheld = oil.kind === 'unavailable' && chicken.display_weight != null
    && Boolean(chicken.oil_unavailable_message);
  const oilValue = oil.kind === 'unavailable' ? (oilWithheld ? 'Unavailable' : 'After weight') : oil.value;

  const marketReady = chicken.market_ready === true;

  if (isUncertain) return (
    <article className="rounded-2xl border border-ink/10 bg-paper p-5 shadow-card">
      <h3 className="font-semibold">
        {chicken.tracking_id != null ? `Chicken ${chicken.tracking_id}` : 'Chicken'}
      </h3>
      <p className="mt-1 text-[13px] font-semibold text-ink">{chicken.disease}</p>
      <p className="mt-3 text-sm">
        {chicken.cannot_assess_reason || chicken.reasoning || chicken.care_tips
          || 'Take a clearer photo with the whole chicken in view.'}
      </p>
      <p className="mt-3 text-sm text-muted">
        {chicken.display_weight != null
          ? `Your entered weight: ${weightText(chicken)} kg${oil.kind !== 'unavailable' ? ` · oil: ${oil.value} mL` : ''}.`
          : 'No confirmed health result or weight estimate from this photo.'}
      </p>
      <div className="mt-3">
        <MeasurementEditor chicken={chicken} onSaved={onMeasurementSaved} />
      </div>
      {chicken.display_weight != null && (
        <div
          className={`mt-3 rounded-xl border px-3.5 py-2.5 ${
            chicken.market_ready
              ? 'border-[#CFDDB8] bg-success-soft'
              : 'border-ink/10 bg-cream-deep/45'
          }`}
        >
          <p className={`text-[11px] font-semibold ${chicken.market_ready ? 'text-sage-dark' : 'text-muted'}`}>
            {chicken.market_ready_label}
          </p>
          {chicken.market_ready_note && (
            <p className="mt-0.5 text-[10px] text-muted">{chicken.market_ready_note}</p>
          )}
        </div>
      )}
    </article>
  );

  return (
    <article className="flex w-full flex-col overflow-hidden rounded-[1.5rem] border border-ink/10 bg-paper shadow-card transition-shadow hover:shadow-card-hover">
      <header className="flex items-center justify-between gap-3 border-b border-ink/10 bg-cream-deep/45 px-5 py-3.5">
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-olive">
          {chicken.tracking_id != null ? `Chicken ${chicken.tracking_id}` : 'Chicken'}
        </span>
      </header>

      <div className="flex flex-1 flex-col gap-4 p-5">
        {/* When the assessment is unclear, the AI's explanation repeats the health message; it lives in View health details. */}
        {chicken.reasoning && health.key !== 'unclear' && <p className="text-sm text-muted">{chicken.reasoning}</p>}

        <div className="grid grid-cols-2 gap-4 border-y border-ink/10 py-4">
          <div>
            <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
              {weightIsScale
                ? 'Weight'
                : weightIsUser
                ? 'Actual weight'
                : chicken.weight_method === 'calibrated_regression'
                  ? 'Calibrated est. (experimental)'
                  : 'AI visual estimate (unvalidated)'}
            </p>
            <p className="mt-1 font-display text-[1.35rem] font-medium text-ink">
              {weightValue}
              {chicken.display_weight != null && (
                <span className="ml-1 text-[11px] font-medium text-muted">kg</span>
              )}
            </p>
            <p className="mt-1 text-xs text-muted">
              {chicken.display_weight == null
                ? (chicken.weight_status?.reasons?.[0]
                  ? `${chicken.weight_status.reasons[0].message} ${chicken.weight_status.reasons[0].action}`
                  : 'Weight could not be estimated from this photo. Add your own scale reading.')
                : weightIsScale
                  ? 'Scale reading'
                : weightIsUser
                  ? 'You entered this; it replaces the AI estimate in totals.'
                  : chicken.weight_method === 'calibrated_regression'
                    ? `Measured from the calibration marker scale${chicken.weight_model_version ? ` (model ${chicken.weight_model_version})` : ''}. Experimental and unverified; check with a scale.`
                  : 'Estimated by AI from the photo, not measured or validated. Enter the scale weight for an accurate value; it replaces this estimate and updates oil and market readiness.'}
            </p>
            {chicken.weight_status?.hints?.[0] && (
              <p className="mt-1 text-[10.5px] text-muted">
                {`${chicken.weight_status.hints[0].message} ${chicken.weight_status.hints[0].action}`}
              </p>
            )}
            {weightIsUser && chicken.weight_prediction_error && (
              <p className="mt-1 text-[10.5px] text-muted">
                Scanner prediction kept for comparison:
                {chicken.weight_prediction_error.regression
                  ? ` regression ${chicken.weight_prediction_error.regression.predicted_kg} kg (${chicken.weight_prediction_error.regression.percentage_error}% off)`
                  : ''}
                {chicken.weight_prediction_error.ai_visual
                  ? ` AI estimate ${chicken.weight_prediction_error.ai_visual.predicted_kg} kg (${chicken.weight_prediction_error.ai_visual.percentage_error}% off)`
                  : ''}.
              </p>
            )}
          </div>
          {fat && (
            <div className="border-l border-ink/10 pl-4">
              <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">Estimated fat</p>
              <p className="mt-1 font-display text-[1.35rem] font-medium text-ink">
                {fat.value}
                <span className="ml-1 text-[11px] font-medium text-muted">{fat.unit}</span>
              </p>
              <p className="mt-1 text-xs text-muted">{fat.badge}</p>
            </div>
          )}
        </div>

        <div className="rounded-xl bg-cream-deep/60 px-3.5 py-3">
          <p className="flex items-center gap-1 text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
            {oil.kind === 'measured' ? 'Actual oil yield' : 'Estimated oil'}
            <span
              className="inline-flex cursor-help text-muted"
              title="Estimated from research data using the chicken's weight. The camera does not see internal fat. Actual extraction results may vary with breed, age, sex, diet and method."
            >
              <MdInfoOutline className="text-xs" aria-hidden="true" />
            </span>
          </p>
          <p className="mt-1 font-display text-[1.35rem] font-medium text-ink">
            {oilValue}
            {oil.kind !== 'unavailable' && (
              <span className="ml-1 text-[11px] font-medium text-muted">{oil.unit}</span>
            )}
          </p>
          {oil.badge && (
            <span className="mt-1 inline-block rounded-full bg-warn-soft px-2 py-0.5 text-[10px] font-semibold text-warn">
              {oil.badge}
            </span>
          )}
          {oil.note && <p className="mt-1 text-[10.5px] leading-snug text-muted">{oil.note}</p>}
        </div>
        {(fat || oil.kind === 'research' || oil.kind === 'experimental') && (
          <p className="-mt-2 text-[10.5px] leading-snug text-muted">
            Fat and oil are estimates of potential extraction results, not direct measurements.
          </p>
        )}

        {chicken.confidence != null && (
        <div>
          <div className="flex items-center justify-between">
            <span className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
              AI Confidence
            </span>
            <span className="text-[11px] font-bold text-sage-dark">
              {chicken.confidence == null ? 'Not provided' : `${Math.round(chicken.confidence)}%`}
            </span>
          </div>
          <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-cream-deep">
            <div
              className="h-1.5 rounded-full bg-sage-dark transition-all duration-500"
              style={{ width: `${chicken.confidence ?? 0}%` }}
              aria-hidden="true"
            />
          </div>
        </div>
        )}

        <div className="flex items-start gap-3">
          <span className={`flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full ${healthTone}`}>
            <MdHealthAndSafety className="text-lg" aria-hidden="true" />
          </span>
          <div className="min-w-0 flex-1">
            <p className="text-[13px] font-semibold text-ink">{health.label}</p>
            {health.detail && <p className="mt-0.5 text-[11px] text-muted">{health.detail}</p>}
            <HealthScreeningPanel screening={chicken.health_screening} showStatus={false} />
          </div>
        </div>

        <div
          className={`rounded-xl border px-3.5 py-2.5 ${
            marketReady
              ? 'border-[#CFDDB8] bg-success-soft'
              : chicken.market_status === 'URGENT_EXAMINATION_REQUIRED'
                ? 'border-critical/30 bg-critical-soft'
                : 'border-ink/10 bg-cream-deep/45'
          }`}
        >
          <p className={`text-[11px] font-semibold ${marketReady ? 'text-sage-dark' : chicken.market_status === 'URGENT_EXAMINATION_REQUIRED' ? 'text-critical' : 'text-muted'}`}>
            {chicken.market_ready_label}
          </p>
          {chicken.market_ready_note && (
            <p className="mt-0.5 text-[10px] text-muted">{chicken.market_ready_note}</p>
          )}
        </div>

        <MeasurementEditor chicken={chicken} onSaved={onMeasurementSaved} />

        {isExpanded && (
          <div className="flex flex-col gap-3">
            <ResearchDetails chicken={chicken} />
            {chicken.breed && (
              <div className="flex items-center gap-2 text-[12px] text-soft">
                <MdOutlinePets className="text-base text-muted" aria-hidden="true" />
                <span>{chicken.breed}</span>
              </div>
            )}
            {chicken.care_tips && (
              <div className="rounded-xl border border-ink/10 bg-cream-deep/45 p-3">
                <span className="text-[9px] font-bold uppercase tracking-[0.12em] text-olive">
                  Observed Condition
                </span>
                <p className="mt-1 text-[11.5px] leading-relaxed text-soft">{chicken.care_tips}</p>
              </div>
            )}
          </div>
        )}

        {hasExtraContent && (
          <Button
            variant="secondary"
            size="sm"
            className="mt-auto w-full"
            onClick={() => setIsExpanded((value) => !value)}
          >
            {isExpanded ? 'Show Less' : 'Show More'}
          </Button>
        )}
      </div>
    </article>
  );
}
