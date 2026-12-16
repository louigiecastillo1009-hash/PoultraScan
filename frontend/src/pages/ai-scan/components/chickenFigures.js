import { fatView, healthConcern, healthState, marketView, oilView, weightText } from '../../../utils/scanPresentation';

// Display strings for one chicken. Presentation only: every number is formatted from the backend value by
// scanPresentation (never recalculated), and a missing value stays missing ("Not available"), never 0.
export const NOT_AVAILABLE = 'Not available';

export function figuresOf(chicken) {
  const health = healthState(chicken);
  const measured = ['user', 'scale'].includes(chicken.weight_source);

  const weight = chicken.display_weight == null ? null : `${weightText(chicken)} kg`;

  const fatInfo = fatView(chicken);
  const fat = fatInfo ? `${fatInfo.value} g` : null;

  const oilInfo = oilView(chicken);
  const oil = oilInfo.kind === 'unavailable' ? null : `${oilInfo.value} ${oilInfo.unit}`;

  return {
    health,
    concern: healthConcern(chicken),
    weight,
    weightMeasured: measured,
    // "Estimated weight" unless the farmer entered it or it was read from a scale.
    weightLabel: measured ? 'Weight' : 'Estimated weight',
    market: marketView(chicken),
    fat,
    fatInfo,
    oil,
    oilInfo,
    oilExperimental: oilInfo.experimental === true,
    oilMeasured: oilInfo.kind === 'measured',
    name: chicken.tracking_id != null ? `Chicken ${chicken.tracking_id}` : 'Chicken',
  };
}
