// Pure presentation rules for a scanned chicken. The backend decides every number; nothing here calculates fat/oil.

// Farmer-facing health words: exactly Healthy, Not Healthy, Unclear. The detailed findings live in Health details.
export const HEALTH_STATE = {
  clear: { key: 'clear', label: 'Healthy', detail: null, severity: 'NONE' },
  concern: { key: 'concern', label: 'Not Healthy', detail: null, severity: null },
  unclear: { key: 'unclear', label: 'Unclear', detail: 'Take a clearer photo.', severity: 'UNKNOWN' },
};

// Shown once per result, never per chicken. Healthy never means guaranteed disease-free.
export const HEALTH_NOTE =
  'Healthy means no visible signs of illness were found. It does not guarantee a chicken is disease-free.';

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

// One short line for a Not Healthy chicken, built only from what the screening actually observed in the photo
// (for example "Possible leg injury"). It never names a disease and is null when nothing specific was observed.
export function healthConcern(chicken) {
  const screening = chicken?.health_screening;
  if (healthState(chicken).key !== 'concern' || !screening) return null;
  const seen = (screening.observations ?? [])
    .filter((o) => o.status === 'OBSERVED' && o.label)
    .map((o) => o.label);
  const unique = [...new Set(seen)].slice(0, 2);
  const parts = unique.length ? [unique.join(', ')] : [];
  if (screening.status === 'URGENT_VET_ASSESSMENT') parts.push('See a veterinarian');
  return parts.length ? parts.join('. ') : null;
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
    return { kind: 'unavailable', value: null, unit: null, badge: null, note: why || 'Shown once a weight is entered' };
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
  const extrapolated = chicken?.oil_method === 'allometric_regression' || chicken?.fat_oil?.is_extrapolated === true;
  return { value, unit: 'g', badge: extrapolated ? 'Experimental estimate' : 'Research estimate' };
}

// Why fat/oil must be read cautiously: extrapolated beyond the five-chicken research range and/or built on an AI visual weight.
export function estimateCaveats(chicken) {
  const out = [];
  const fo = chicken?.fat_oil || {};
  if (chicken?.oil_method === 'allometric_regression' || fo.is_extrapolated === true) {
    out.push('Fat and oil for this weight are experimental: extrapolated beyond the research range (1.6-2.5 kg) and not independently validated.');
  }
  if (chicken?.display_weight != null && !['scale', 'user'].includes(chicken?.weight_source) && chicken?.weight_method !== 'calibrated_regression') {
    out.push('The weight is an AI visual estimate, not a measurement, so fat and oil inherit its uncertainty.');
  }
  return out;
}


// Weight shown on the main card: the one-decimal weight the backend used (shown as received). Market readiness
// and accuracy keep using the raw weight.
export function weightText(chicken) {
  const processed = num(chicken?.fat_oil?.display_weight_kg ?? chicken?.fat_oil?.processed_weight_kg);
  if (processed != null) return processed.toFixed(1);          // the backend's one-decimal weight, shown as received
  return formatWeightKg(chicken?.display_weight);
}

export function displayWeight(chicken) {
  const processed = num(chicken?.fat_oil?.display_weight_kg ?? chicken?.fat_oil?.processed_weight_kg);
  return processed ?? num(chicken?.display_weight);
}
