// Pure presentation rules for a scanned chicken. The backend decides every number; nothing here calculates fat/oil.

export const HEALTH_STATE = {
  clear: { key: 'clear', label: 'No visible warning signs', detail: null, severity: 'NONE' },
  concern: { key: 'concern', label: 'Possible health concern', detail: null, severity: null },
  unclear: {
    key: 'unclear',
    label: 'Health assessment unclear',
    detail: 'Some areas of the chicken were not visible clearly. Try a clearer photo or another angle.',
    severity: 'UNKNOWN',
  },
};

const CONCERN = new Set([
  'POSSIBLE_VISIBLE_ABNORMALITIES',
  'FURTHER_EXAMINATION_RECOMMENDED',
  'URGENT_VET_ASSESSMENT',
]);
const UNCLEAR = new Set(['INSUFFICIENT_VISUAL_EVIDENCE', 'RESCAN_REQUIRED']);

// ONE authoritative health state. The screening status wins over the legacy severity/healthy fields, because the
// backend stores severity "NONE" for scans whose evidence was insufficient (which must never read as "no signs").
export function healthState(chicken) {
  const status = chicken?.health_screening?.status;
  if (UNCLEAR.has(status)) return HEALTH_STATE.unclear;
  if (CONCERN.has(status)) return HEALTH_STATE.concern;
  if (status === 'NO_VISIBLE_ABNORMALITIES') return HEALTH_STATE.clear;
  if (chicken?.healthy === false) return HEALTH_STATE.concern;
  if (chicken?.healthy === true) return HEALTH_STATE.clear;
  return HEALTH_STATE.unclear;
}

const num = (v) => {
  if (v == null || typeof v === 'boolean' || (typeof v === 'string' && v.trim() === '')) return null;
  if (typeof v !== 'number' && typeof v !== 'string') return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
};

// ---- numerical presentation policy (the ONLY place numbers are formatted for scan results) ------------------------
// Calculations always use full-precision backend values. These functions only decide what to SHOW and never feed back.
//   primary fat / oil volume : whole number, TRUNCATED (never rounded), "<1" for a positive value below one
//   scientific details        : fixed decimals (2 for g / mL / %), formatted once from the full-precision value
//   weight                    : the backend already truncated it to one decimal; it is displayed, never recomputed
// Unavailable (null/undefined/''/NaN/Infinity/negative) returns null: it is never turned into 0.
export function formatWholeEstimate(value) {
  const n = num(value);
  if (n == null || n < 0) return null;
  if (n > 0 && n < 1) return '<1';
  return String(Math.trunc(n));
}

export function formatScientific(value, decimals = 2) {
  const n = num(value);
  return n == null ? null : n.toFixed(decimals);
}

export const formatPercent = (value, decimals = 2) => {
  const t = formatScientific(value, decimals);
  return t == null ? null : `${t}%`;
};

export function formatWeightKg(value) {
  const n = num(value);
  return n == null || n <= 0 ? null : String(n);   // backend-truncated one-decimal weight (or the raw reading as received)
}

// One decimal is kept ONLY for values a person typed in (measured oil), where truncating would hide their own data.
export const oneDecimal = (v) => (num(v) == null ? null : (Math.round(Number(v) * 10) / 10).toFixed(1));

// Authoritative full-precision estimates from the backend record (the stored DB columns are coarser).
export function authoritativeOilMl(chicken) {
  const research = ['research_regression', 'allometric_regression'].includes(chicken?.oil_method);
  if (chicken?.oil_source === 'user' || !research) return num(chicken?.display_oil_ml);
  return num(chicken?.fat_oil?.estimated_oil_ml) ?? num(chicken?.display_oil_ml);
}

export function authoritativeFatG(chicken) {
  return num(chicken?.fat_oil?.estimated_fat_g) ?? num(chicken?.display_fat_g);
}

// Total over chickens: sum the authoritative values, then format the total once.
export function totalOil(chickens) {
  const values = (chickens ?? []).map(authoritativeOilMl).filter((v) => v != null);
  return values.length ? values.reduce((a, b) => a + b, 0) : null;
}

// Which oil text to show. Values are formatted only; an unavailable oil estimate is one concise message.
export function oilView(chicken) {
  const measured = chicken?.oil_source === 'user';
  const fo = chicken?.fat_oil || {};
  const experimental = chicken?.oil_method === 'allometric_regression' || fo.is_extrapolated === true;
  const research = chicken?.oil_method === 'research_regression' || experimental;
  const ml = authoritativeOilMl(chicken);
  if (measured && ml != null) return { kind: 'measured', value: oneDecimal(ml), unit: 'mL', badge: null, note: 'You entered this value' };
  if (ml == null || ml < 0) {
    const why = chicken?.oil_unavailable_message;
    return { kind: 'unavailable', value: null, unit: null, badge: null, note: why || 'Calculated as soon as a weight is entered' };
  }
  if (experimental) {
    return {
      kind: 'experimental', value: formatWholeEstimate(ml), unit: 'mL', badge: 'Experimental estimate',
      note: 'Estimated beyond the current research weight range.',
    };
  }
  if (research) {
    return { kind: 'research', value: formatWholeEstimate(ml), unit: 'mL', badge: 'Research estimate', note: null };
  }
  return { kind: 'legacy', value: formatWholeEstimate(ml), unit: 'mL', badge: null, note: 'Earlier estimate, unvalidated' };
}

// Estimated (never detected, never total body) fat from the research regression.
export function fatView(chicken) {
  const research = chicken?.oil_method === 'research_regression' || chicken?.oil_method === 'allometric_regression';
  const value = formatWholeEstimate(authoritativeFatG(chicken));
  if (!research || chicken?.oil_source === 'user' || value == null) return null;
  return { value, unit: 'g', badge: 'Research estimate' };
}

const WEIGHT_SOURCE_LABEL = {
  scale: 'Scale reading', user: 'Entered by you', ai: 'Estimated from the photo',
  calibrated_regression: 'Calibrated estimate',
};
const fixed = formatScientific;

// Weight shown on the main card: the one-decimal weight the regression used (backend-truncated). Everything else
// (market readiness, accuracy) keeps using the raw weight; it is shown in the research details.
export function weightText(chicken) {
  const processed = num(chicken?.fat_oil?.display_weight_kg ?? chicken?.fat_oil?.processed_weight_kg);
  if (processed != null) return processed.toFixed(1);          // the backend's one-decimal weight, shown as received
  return formatWeightKg(chicken?.display_weight);
}

export function displayWeight(chicken) {
  const processed = num(chicken?.fat_oil?.display_weight_kg ?? chicken?.fat_oil?.processed_weight_kg);
  return processed ?? num(chicken?.display_weight);
}

// Research details for the expandable section. Every number comes from the backend prediction of THIS chicken;
// nothing is recalculated here except laying out the researchers' formulas with those same numbers.
export function researchDetails(chicken) {
  const fo = chicken?.fat_oil;
  if (!fo || fo.status !== 'OK') return null;
  const fat = fixed(fo.estimated_fat_g ?? chicken?.estimated_fat_g);
  const oilG = fixed(fo.estimated_oil_g ?? chicken?.estimated_oil_g);
  const oilMl = fixed(fo.estimated_oil_ml ?? chicken?.display_oil_ml);
  const yieldPct = fixed(fo.estimated_oil_yield_pct ?? fo.individual_yield_estimate_pct);
  const density = num(fo.density_g_ml);
  const sections = [];

  const weightRows = [];
  if (num(fo.raw_weight_kg) != null) weightRows.push(['Original weight', `${fo.raw_weight_kg} kg`]);
  if (num(fo.processed_weight_kg) != null) weightRows.push(['Weight used for calculation', `${formatScientific(fo.processed_weight_kg, 1)} kg`]);
  if (fo.weight_processing_method === 'truncate_one_decimal') weightRows.push(['Weight processing', 'Truncated to one decimal place']);
  const src = WEIGHT_SOURCE_LABEL[chicken?.weight_source];
  if (src) weightRows.push(['Weight source', src]);
  if (weightRows.length) sections.push({ title: 'Weight', rows: weightRows });

  const material = [];
  if (fat != null) material.push(['Estimated collected fat', `${fat} g`]);
  if (oilG != null) material.push(['Estimated extracted oil', `${oilG} g`]);
  if (material.length) sections.push({ title: 'Estimated amounts', rows: material });

  if (yieldPct != null) {
    sections.push({
      title: 'Individual oil yield',
      rows: [['Estimated individual oil yield', `${yieldPct}%`]],
      formula: 'Oil yield (%) = Extracted oil mass / Collected fat mass × 100',
      calculation: fat != null && oilG != null ? `${oilG} / ${fat} × 100 = ${yieldPct}%` : null,
      hint: 'Derived from the two estimates above; not a measured or average yield.',
    });
  }
  if (oilMl != null && density != null) {
    sections.push({
      title: 'Oil volume',
      rows: [['Oil density', `${density} g/mL`], ['Estimated oil volume', `${oilMl} mL`]],
      formula: 'Oil volume (mL) = Extracted oil mass / Oil density',
      calculation: oilG != null ? `${oilG} / ${density} = ${oilMl} mL` : null,
    });
  }

  const method = [['Prediction method', fo.is_extrapolated ? 'Power-law (allometric) regression' : 'Linear regression on live weight']];
  if (fo.model_status) method.push(['Model status', fo.model_status === 'approved' ? 'Approved' : 'Experimental']);
  if (fo.oil_model_version) method.push(['Model version', fo.oil_model_version]);
  if (fo.training_sample_count != null) method.push(['Research chickens used', String(fo.training_sample_count)]);
  const obs = fo.observed_research_range_kg || fo.supported_weight_range_kg;
  if (obs) method.push(['Observed research weight range', `${obs.min}-${obs.max} kg`]);
  method.push(['Beyond the observed range', fo.is_extrapolated ? 'Yes' : 'No']);
  sections.push({ title: 'Methodology', rows: method });

  const notes = ['Main results are truncated for readability. Scientific calculations retain their original precision.',
    'Fat and oil values are research-based estimates of potential extraction results. Actual quantities may vary.'];
  if (fo.is_extrapolated) {
    notes.push('This estimate is outside the observed research weight range and has not been independently validated.');
  } else if (fo.raw_within_observed_research_range === false) {
    notes.push('The original weight is above the observed research range; the one-decimal weight used for the calculation falls inside it.');
  }
  return { sections, extrapolated: fo.is_extrapolated === true, notes };
}
