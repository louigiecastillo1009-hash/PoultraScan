import { marketView as readiness } from './marketReadiness.js';

export { marketView, marketCounts } from './marketReadiness.js';

// Pure presentation rules for a scanned chicken. The backend decides every number; nothing here calculates fat/oil.

// Farmer-facing health words: Healthy, Not Healthy, and (only when a photo genuinely cannot support either) Retake Photo.
// The internal key stays 'unclear'; the words a farmer reads are chosen here, once.
export const HEALTH_STATE = {
  clear: { key: 'clear', label: 'Healthy', detail: null, severity: 'NONE' },
  concern: { key: 'concern', label: 'Not Healthy', detail: null, severity: null },
  unclear: { key: 'unclear', label: 'Retake Photo', detail: "Take a clearer photograph showing the chicken's body and head.", severity: 'UNKNOWN' },
};

// Shown once per result, never per chicken. Healthy never means guaranteed disease-free.
export const HEALTH_NOTE = 'Health results are based on visible physical signs and are not a veterinary diagnosis.';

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

// What the Show More details say about health, in plain words. Built only from what the screening actually recorded.
//   Healthy      -> "No visible health concerns detected."
//   Not Healthy  -> the visible abnormality (when one was named) + the recommendation
//   Retake Photo -> only the instruction to retake
export function healthObservation(chicken) {
  const state = healthState(chicken);
  if (state.key === 'clear') return 'No visible health concerns detected.';
  if (state.key !== 'concern') return null;
  const seen = (chicken?.health_screening?.observations ?? []).filter((o) => o.status === 'OBSERVED' && o.label).map((o) => o.label);
  return [...new Set(seen)].slice(0, 3).join(', ') || 'A visible health concern was detected.';
}

export function healthRecommendation(chicken) {
  const state = healthState(chicken);
  if (state.key === 'unclear') return state.detail;
  if (state.key !== 'concern') return null;
  return chicken?.health_screening?.status === 'URGENT_VET_ASSESSMENT' ? 'See a veterinarian.' : 'Health check recommended.';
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

// Which oil value to show. Values are formatted only. `experimental` is the one flag the interface reads to decide whether the
// single qualification says so (see estimateNote); explanatory sentences about WHY live in the backend record, not here.
export function oilView(chicken) {
  const measured = chicken?.oil_source === 'user';
  const fo = chicken?.fat_oil || {};
  const experimental = chicken?.oil_method === 'allometric_regression' || fo.is_extrapolated === true;
  const research = chicken?.oil_method === 'research_regression' || experimental;
  const ml = authoritativeOilMl(chicken);
  if (measured && ml != null) return { kind: 'measured', value: oneDecimal(ml), unit: 'mL', experimental: false, note: null };
  if (ml == null || ml < 0) {
    const why = chicken?.oil_unavailable_message;
    return { kind: 'unavailable', value: null, unit: null, experimental: false, note: why || 'Needs a weight first.' };
  }
  if (experimental) {
    return { kind: 'experimental', value: formatWholeEstimate(ml), unit: 'mL', experimental: true, note: null };
  }
  if (research) {
    return { kind: 'research', value: formatWholeEstimate(ml), unit: 'mL', experimental: false, note: null };
  }
  // Earlier estimate (assumed fat share) that was never validated: identified as experimental rather than presented as plain.
  return { kind: 'legacy', value: formatWholeEstimate(ml), unit: 'mL', experimental: true, note: null };
}

// Estimated (never detected, never total body) fat from the research regression.
export function fatView(chicken) {
  const research = chicken?.oil_method === 'research_regression' || chicken?.oil_method === 'allometric_regression';
  const value = formatWholeEstimate(authoritativeFatG(chicken));
  if (!research || chicken?.oil_source === 'user' || value == null) return null;
  const extrapolated = chicken?.oil_method === 'allometric_regression' || chicken?.fat_oil?.is_extrapolated === true;
  return { value, unit: 'g', experimental: extrapolated };
}

// ---- one disclaimer per result (never repeated under each chicken or measurement) -----------------------------------
// Names only what is actually an estimate in what is shown: a weight typed in or read from a scale is not, a market-readiness
// verdict always rests on a visual health check. Returns null when nothing shown is an estimate.
const MEASURED_SOURCES = ['scale', 'user'];
export const ESTIMATE_ALL = 'Weight, fat, oil, and market readiness are estimated from visual assessment.';

export function estimateNote(chickens) {
  const list = (Array.isArray(chickens) ? chickens : [chickens]).filter(Boolean);
  const parts = [];
  if (list.some((c) => c.display_weight != null && !MEASURED_SOURCES.includes(c.weight_source))) parts.push('weight');
  if (list.some((c) => authoritativeFatG(c) != null)) parts.push('fat');
  if (list.some((c) => authoritativeOilMl(c) != null && c.oil_source !== 'user')) parts.push('oil');
  if (list.some((c) => readiness(c).key !== 'review')) parts.push('market readiness');
  if (!parts.length) return null;
  const head = parts.length > 2 ? `${parts.slice(0, -1).join(', ')}, and ${parts.at(-1)}` : parts.join(' and ');
  return `${head.charAt(0).toUpperCase()}${head.slice(1)} ${parts.length === 1 ? 'is' : 'are'} estimated from visual assessment.`;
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
