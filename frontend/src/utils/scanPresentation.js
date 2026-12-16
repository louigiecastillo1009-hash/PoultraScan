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

// ---- one qualification per result (never repeated under each measurement) ---------------------------------------
export const APPROXIMATE = 'Approximate values.';
export const APPROXIMATE_EXPERIMENTAL = 'Approximate values. Fat and oil estimates are experimental.';
const MEASURED_SOURCES = ['scale', 'user'];

// Returns the one line to show for a chicken or a list of chickens, or null when every number shown was entered/read by the
// farmer (nothing is approximate). "Experimental" appears only when the backend flagged the fat/oil estimate that way
// (extrapolated beyond the research range, or an unvalidated legacy estimate): a validated-range result is not labelled so.
export function estimateNote(chickens) {
  const list = (Array.isArray(chickens) ? chickens : [chickens]).filter(Boolean);
  const isEstimate = (c) =>
    (c.display_weight != null && !MEASURED_SOURCES.includes(c.weight_source)) ||
    authoritativeFatG(c) != null ||
    (authoritativeOilMl(c) != null && c.oil_source !== 'user');
  const estimated = list.filter(isEstimate);
  if (!estimated.length) return null;
  const experimental = estimated.some((c) => fatView(c)?.experimental === true || (oilView(c).kind !== 'unavailable' && oilView(c).experimental === true));
  return experimental ? APPROXIMATE_EXPERIMENTAL : APPROXIMATE;
}

// Market readiness in three plain words (plus the urgent health case, which is never softened). The backend decides the status
// and thresholds; this only chooses what to read. `reason` is one short phrase or null.
export function marketView(chicken) {
  const status = chicken?.market_status;
  const stored = chicken?.market_ready_label;
  const weight = num(chicken?.display_weight);
  const target = num(chicken?.market_target_kg);
  const ready = status === 'MARKET_READY_PRELIMINARY' || (!status && (chicken?.market_ready === true || stored === 'Market ready' || stored === 'Ready for market'));
  if (ready) return { key: 'ready', label: 'Ready', reason: null };
  // An AI-estimated weight (never a measured one) can only give an explicitly estimated result.
  const estimated = chicken?.weight_method === 'legacy_visual';
  if (status === 'MARKET_LIKELY_READY') return { key: 'likely', label: 'Likely ready (estimate)', reason: null };
  if (status === 'PENDING_HEALTH_REVIEW') return { key: 'health', label: 'Health check needed', reason: null };
  if (status === 'URGENT_EXAMINATION_REQUIRED') return { key: 'urgent', label: 'Needs a vet check', reason: 'Health concern flagged.' };
  if (status === 'NOT_MARKET_READY' || (!status && (stored === 'Not ready' || stored === 'Not yet ready'))) {
    return { key: 'not_ready', label: estimated ? 'Not yet ready (estimate)' : 'Not yet ready', reason: weight != null && target != null && weight < target ? 'Below target weight.' : null };
  }
  const reason =
    status === 'RESCAN_REQUIRED' ? 'Retake the photo.'
        : weight == null ? 'No weight available.'
          : status === 'NEEDS_CHECKING' ? 'Weight is only an estimate.'
            : status === 'PENDING_ASSESSMENT' ? 'Health check unclear.'
              : null;
  return { key: 'unable', label: 'Unable to assess', reason };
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
