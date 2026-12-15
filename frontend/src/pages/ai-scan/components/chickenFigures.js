import { fatView, healthConcern, healthState, oilView, weightText } from '../../../utils/scanPresentation';

// Display strings for one chicken. Presentation only: every number is formatted from the backend value by
// scanPresentation (never recalculated), and a missing value stays missing ("Not available"), never 0.
export const NOT_AVAILABLE = 'Not available';

export function figuresOf(chicken) {
  const health = healthState(chicken);
  const measured = ['user', 'scale'].includes(chicken.weight_source);

  const weight =
    chicken.display_weight == null ? null : `${measured ? '' : '~'}${weightText(chicken)} kg`;

  const fatInfo = fatView(chicken);
  const fat = fatInfo ? `${fatInfo.value} g` : null;

  const oilInfo = oilView(chicken);
  const oil = oilInfo.kind === 'unavailable' ? null : `${oilInfo.value} ${oilInfo.unit}`;

  return {
    health,
    concern: healthConcern(chicken),
    weight,
    weightMeasured: measured,
    fat,
    fatInfo,
    oil,
    oilInfo,
    oilExperimental: oilInfo.kind === 'experimental',
    oilMeasured: oilInfo.kind === 'measured',
    name: chicken.tracking_id != null ? `Chicken ${chicken.tracking_id}` : 'Chicken',
  };
}

// One line explaining where the weight came from. Mirrors the earlier card wording, shortened.
export function weightNote(chicken) {
  if (chicken.display_weight == null) {
    const reason = chicken.weight_status?.reasons?.[0];
    return reason
      ? `${reason.message} ${reason.action}`
      : 'Weight could not be estimated from this photo. Add your own scale reading.';
  }
  if (chicken.weight_source === 'scale') return 'Scale reading.';
  if (chicken.weight_source === 'user') return 'You entered this weight. It replaces the AI estimate in totals.';
  if (chicken.weight_method === 'calibrated_regression') {
    return `Estimated from the marker in the photo${
      chicken.weight_model_version ? ` (model ${chicken.weight_model_version})` : ''
    }. Experimental: confirm with a scale.`;
  }
  return 'Estimated by AI from the photo, not measured. Enter the scale weight for an accurate value.';
}
