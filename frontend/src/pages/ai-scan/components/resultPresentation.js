import { diseaseText, marketLabel } from '../../../utils/plainLanguage.js';
import { authoritativeFatG, authoritativeOilMl } from '../../../utils/scanPresentation.js';

// Presentation only: keep persisted/provider states intact.
export function presentChicken(chicken) {
  const unavailable =
    chicken.assessment_status === 'UNAVAILABLE' || chicken.model_version === 'n/a';
  const retake = chicken.assessable === false || chicken.disease === 'CANNOT_ASSESS';

  let disease = diseaseText(chicken);
  if (retake) disease = 'Please retake the photo';
  else if (unavailable) disease = 'Health check unavailable. Please try again.';
  else if (chicken.disease === 'UNKNOWN') disease = 'No clear signs';

  // User corrections win over AI estimates; the original estimate stays on
  // the object so the card can still show what the scan produced.
  const weight =
    chicken.effective_weight ?? chicken.measured_weight_kg ?? chicken.estimated_weight ?? null;
  const oil =
    chicken.effective_oil_ml ?? chicken.measured_oil_ml ?? chicken.estimated_oil_ml ?? null;
  const weightSource =
    chicken.weight_source ??
    (chicken.measured_weight_kg != null ? 'user' : chicken.estimated_weight != null ? 'ai' : null);
  const oilSource =
    chicken.oil_source ??
    (chicken.measured_oil_ml != null ? 'user' : chicken.estimated_oil_ml != null ? 'ai' : null);

  return {
    ...chicken,
    assessable: !retake && !unavailable,
    disease,
    display_weight: weight == null ? null : Number(weight),
    display_oil_ml: oil == null ? null : (authoritativeOilMl({ ...chicken, display_oil_ml: oil }) ?? Number(oil)),
    // Fat/oil come from the backend research regression; the UI only formats them (never recalculates).
    display_fat_g: chicken.estimated_fat_g == null ? null : (authoritativeFatG(chicken) ?? Number(chicken.estimated_fat_g)),
    oil_is_research: ['research_regression', 'allometric_regression'].includes(chicken.oil_method),
    oil_unavailable_message:
      oil == null && chicken.oil_status?.reasons?.[0] ? chicken.oil_status.reasons[0].message : null,
    weight_source: weightSource,
    weight_method:
      chicken.weight_method ??
      (weightSource === 'user' ? 'user_measured' : weightSource === 'ai' ? 'legacy_visual' : null),
    oil_source: oilSource,
    market_ready_label: marketLabel(chicken),
    breed: chicken.breed?.toUpperCase() === 'UNKNOWN' ? null : chicken.breed,
  };
}
