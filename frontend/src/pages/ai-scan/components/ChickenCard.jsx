import { useState } from 'react';
import {
  MdHealthAndSafety,
  MdInfoOutline,
  MdOutlinePets,
} from 'react-icons/md';

import { Button } from '../../../components/index';
import { SEVERITY_STYLES } from '../../../constant/severity';
import HealthScreeningPanel from './HealthScreeningPanel';
import MeasurementEditor from './MeasurementEditor';

export default function ChickenCard({ chicken, onMeasurementSaved }) {
  const [isExpanded, setIsExpanded] = useState(false);
  const severity = SEVERITY_STYLES[chicken.severity?.toUpperCase()] || SEVERITY_STYLES.UNKNOWN;
  const isUncertain = chicken.assessable === false;
  const hasExtraContent = Boolean(chicken.breed || chicken.care_tips);

  const healthTone =
    chicken.healthy === true ? 'bg-sage-soft text-sage-dark'
      : chicken.healthy === false ? 'bg-critical-soft text-critical'
        : 'bg-cream-deep text-muted';
  const healthLine =
    chicken.healthy === true ? 'No health issues detected'
      : chicken.healthy === false ? 'Health issue flagged'
        : 'No specific condition identified in this photo';

  const weightIsUser = chicken.weight_source === 'user';
  // The backend picked this weight (services.weight_selection); the card only displays it.
  const weightIsScale = chicken.weight_source === 'scale';
  const weightIsMeasured = weightIsUser || weightIsScale;
  const oilIsUser = chicken.oil_source === 'user';
  const weightValue =
    chicken.display_weight == null
      ? 'Enter weight'
      : `${weightIsMeasured ? '' : '~'}${chicken.display_weight}`;
  const oilInGrams = chicken.display_oil_ml == null && chicken.estimated_oil_g != null;
  const oilIsResearch = chicken.oil_is_research === true && !oilIsUser;
  // Weight known but the research estimate was withheld (e.g. outside the studied weight range).
  const oilWithheld = chicken.display_oil_ml == null && !oilInGrams && chicken.display_weight != null
    && chicken.oil_unavailable_message;
  const oilValue =
    chicken.display_oil_ml == null && !oilInGrams
      ? (oilWithheld ? 'Unavailable' : 'After weight')
      : oilInGrams
        ? `~${Math.round(chicken.estimated_oil_g)}`
        : oilIsResearch
          ? `~${Number(chicken.display_oil_ml).toFixed(1)}`
          : `${oilIsUser ? '' : '~'}${Math.round(chicken.display_oil_ml)}`;

  const marketReady = chicken.market_ready === true;
  const severityLabel =
    chicken.severity === 'NONE'
      ? 'No visible signs'
      : chicken.severity === 'UNKNOWN'
        ? 'No clear signs'
        : severity.label;

  if (isUncertain) return (
    <article className="rounded-2xl border border-ink/10 bg-paper p-5 shadow-card">
      <h3 className="font-semibold">
        Chicken {chicken.tracking_id} — {chicken.disease}
      </h3>
      <p className="mt-3 text-sm">
        {chicken.cannot_assess_reason || chicken.reasoning || chicken.care_tips
          || 'Take a clearer photo with the whole chicken in view.'}
      </p>
      <p className="mt-3 text-sm text-muted">
        {chicken.display_weight != null
          ? `Your entered weight: ${chicken.display_weight} kg${chicken.display_oil_ml != null ? ` · oil: ${Math.round(chicken.display_oil_ml)} mL` : ''}.`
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
          Chicken {chicken.tracking_id ?? '—'}
        </span>
        <span className={`badge ${severity.bg} ${severity.text}`}>
          <span className={`h-1.5 w-1.5 rounded-full ${severity.dot}`} aria-hidden="true" />
          {severityLabel}
        </span>
      </header>

      <div className="flex flex-1 flex-col gap-4 p-5">
        {chicken.reasoning && <p className="text-sm text-muted">{chicken.reasoning}</p>}
        <div className="flex items-center gap-3">
          <span className={`flex h-9 w-9 items-center justify-center rounded-full ${healthTone}`}>
            <MdHealthAndSafety className="text-lg" aria-hidden="true" />
          </span>
          <div className="min-w-0">
            <p className="text-[13px] font-semibold text-ink">{chicken.disease}</p>
            <p
              className={`mt-0.5 text-[11px] ${
                chicken.healthy === false ? 'text-critical' : 'text-muted'
              }`}
            >
              {healthLine}
            </p>
          </div>
        </div>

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
          <div className="border-l border-ink/10 pl-4">
            <p className="flex items-center gap-1 text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
              {oilIsUser ? 'Actual oil yield' : 'Estimated oil'}
              <span
                className="inline-flex cursor-help text-muted"
                title="Estimated from research data using the chicken's weight. The camera does not see internal fat. Actual extraction results may vary with breed, age, sex, diet and method."
              >
                <MdInfoOutline className="text-xs" aria-hidden="true" />
              </span>
            </p>
            <p className="mt-1 font-display text-[1.35rem] font-medium text-ink">
              {oilValue}
              {chicken.display_oil_ml != null && (
                <span className="ml-1 text-[11px] font-medium text-muted">mL</span>
              )}
            </p>
            <p className="mt-0.5 text-[9.5px] text-muted">
              {chicken.display_oil_ml == null && !oilInGrams
                ? (oilWithheld ? chicken.oil_unavailable_message : 'Calculated as soon as a weight is entered')
                : oilIsUser
                  ? 'You entered this value'
                  : oilIsResearch
                    ? 'Research estimate (experimental)'
                    : chicken.oil_method === 'regression'
                      ? 'Regression estimate (experimental)'
                      : 'Earlier estimate, unvalidated'}
            </p>
          </div>
        </div>

        {oilIsResearch && chicken.display_fat_g != null && (
          <div className="-mt-1 rounded-xl bg-cream-deep/60 px-3 py-2.5">
            <div className="flex items-baseline justify-between gap-3">
              <p className="text-[9px] font-bold uppercase tracking-[0.14em] text-olive">
                Estimated chicken fat
              </p>
              <p className="font-display text-[1.1rem] font-medium text-ink">
                ~{Math.round(chicken.display_fat_g)}
                <span className="ml-1 text-[11px] font-medium text-muted">g</span>
              </p>
            </div>
            <p className="mt-1 text-[10.5px] leading-snug text-muted">
              Experimental research estimate. Estimated from research data. Actual extraction results may vary.
            </p>
          </div>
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

        <HealthScreeningPanel screening={chicken.health_screening} />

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
