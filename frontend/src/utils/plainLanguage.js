/**
 * Farmer-facing wording shared across the app. Internal codes (statuses, enums, API fields) never
 * change; this module only decides what a person reads for each one, so a status says the same thing
 * on every screen. It also normalises scans saved BEFORE the wording was simplified (their stored
 * labels are old), by mapping from the stable code rather than trusting the stored text.
 *
 * Rules: short sentences, everyday words, say what to do next. Estimates are always worded as
 * estimates. Nothing here claims a bird is healthy, certified or measured unless it was.
 */

// ---- health screening ------------------------------------------------------------------------
export const HEALTH = {
  NO_VISIBLE_ABNORMALITIES: {
    label: 'No visible health issues detected',
    summary: 'The visible parts of the chicken appear normal. A photo cannot confirm a chicken is healthy.',
  },
  POSSIBLE_VISIBLE_ABNORMALITIES: {
    label: 'Possible health issues',
    summary: 'Something unusual was seen. Watch this chicken and check it again.',
  },
  FURTHER_EXAMINATION_RECOMMENDED: {
    label: 'Further health checks recommended',
    summary: 'The signs seen need a closer look. Ask a veterinarian to check this chicken.',
  },
  URGENT_VET_ASSESSMENT: {
    label: 'Urgent: see a veterinarian',
    summary: 'Serious signs were seen. Keep this chicken apart and contact a veterinarian now.',
  },
  INSUFFICIENT_VISUAL_EVIDENCE: {
    label: 'Unable to check health clearly',
    summary: 'The photo did not show enough to check this chicken. Take a clearer photo.',
  },
  RESCAN_REQUIRED: {
    label: 'Please retake the photo',
    summary: 'The chicken could not be checked from this photo. Retake it with the whole bird in view.',
  },
};

/** Label and one-line summary for a stored screening, tolerating old saved scans. */
export function healthText(screening) {
  const known = HEALTH[screening?.status];
  return {
    label: known?.label ?? screening?.status_label ?? 'Health check unavailable',
    summary: known?.summary ?? screening?.summary ?? '',
  };
}

// Labels stored on scans saved before the wording was simplified.
const LEGACY_DISEASE = {
  'No visible abnormalities in assessed regions': HEALTH.NO_VISIBLE_ABNORMALITIES.label,
  'Possible visible abnormalities': HEALTH.POSSIBLE_VISIBLE_ABNORMALITIES.label,
  'Further examination recommended': HEALTH.FURTHER_EXAMINATION_RECOMMENDED.label,
  'Urgent veterinary assessment recommended': HEALTH.URGENT_VET_ASSESSMENT.label,
  'Insufficient visual evidence': HEALTH.INSUFFICIENT_VISUAL_EVIDENCE.label,
  'Rescan required': HEALTH.RESCAN_REQUIRED.label,
  'No clear signs detected': 'No clear signs',
};

/** Display text for the stored `disease` field (current or legacy). */
export function diseaseText(chicken) {
  const status = chicken?.health_screening?.status;
  if (status && HEALTH[status]) return HEALTH[status].label;
  return LEGACY_DISEASE[chicken?.disease] ?? chicken?.disease;
}

export const REGION_NAME = (region) => (region ? region.charAt(0).toUpperCase() + region.slice(1) : '');

// ---- market readiness ------------------------------------------------------------------------
// By status code when present; the legacy map covers scans saved with the earlier labels.
export const MARKET_BY_STATUS = {
  MARKET_READY_PRELIMINARY: 'Ready for market',
  NOT_MARKET_READY: 'Not yet ready',
  PENDING_HEALTH_REVIEW: 'Needs health check',
  PENDING_ASSESSMENT: 'Needs further checking',
  RESCAN_REQUIRED: 'Retake the photo',
  URGENT_EXAMINATION_REQUIRED: 'Needs a vet check now',
};
const MARKET_LEGACY = {
  'Market ready': 'Ready for market',
  'Not ready': 'Not yet ready',
  'Check weight': 'Needs weight measurement',
  'Pending health review': 'Needs health check',
  'Pending assessment': 'Needs further checking',
  'Rescan required': 'Retake the photo',
  'Urgent examination required': 'Needs a vet check now',
};

export function marketLabel(chicken) {
  const stored = chicken?.market_ready_label;
  if (stored && MARKET_LEGACY[stored]) return MARKET_LEGACY[stored];
  if (stored) return stored;
  if (chicken?.market_status && MARKET_BY_STATUS[chicken.market_status]) return MARKET_BY_STATUS[chicken.market_status];
  return chicken?.market_ready ? 'Ready for market' : 'Needs weight measurement';
}

// ---- weight and oil --------------------------------------------------------------------------
export const WEIGHT_TEXT = {
  user_measured: { label: 'Weighed on a scale', note: 'You entered this weight.' },
  calibrated_regression: {
    label: 'Estimated from measurements',
    note: 'Measured from the marker in the photo. It is an estimate and has not been checked on your farm yet.',
  },
  legacy_visual: {
    label: 'Estimated by AI — not measured',
    note: 'Estimated by AI from the photo. Enter the scale weight for an accurate value.',
  },
};
export const WEIGHT_UNAVAILABLE = 'Weight could not be estimated from this photo. Enter the weight from your scale.';
export const OIL_ESTIMATE_NOTE =
  'Estimated from the chicken’s weight using an assumed fat share. Real oil yield varies with breed, age and condition.';

// ---- errors ----------------------------------------------------------------------------------
const TECHNICAL = /traceback|exception|undefined|nonetype|sqlalchemy|\bsql\b|econn|api[_ -]?key|\.env\b|\.json\b|\.onnx\b|scan_session_id|http \d{3}|status code|\bgemini\b|\bgroq\b|openrouter|cloudflare|\bmodel\b.*\b(path|file)\b/i;

const BY_STATUS = {
  401: 'Please sign in again.',
  403: 'You do not have access to this.',
  404: 'We couldn’t find that. Please refresh and try again.',
  409: 'That already exists.',
  413: 'That photo is too large. Please use a smaller one.',
  422: 'Please check the details and try again.',
  429: 'The scanner is busy. Please try again in a moment.',
};

/**
 * A message a farmer can act on. Server errors already carry a friendly message (apiRequest sets
 * `kind`); plain 4xx messages from the backend are kept when they read as plain language; anything
 * that looks technical is replaced. Failures are never all described as connection problems.
 */
export function plainError(error, fallback = 'Something went wrong. Please try again.') {
  if (!error) return fallback;
  if (error.kind) return error.message;                          // timeout / network / unavailable / server
  const message = typeof error.message === 'string' ? error.message.trim() : '';
  if (error.status && BY_STATUS[error.status] && (!message || TECHNICAL.test(message) || message.includes(':'))) {
    return BY_STATUS[error.status];
  }
  if (!message || TECHNICAL.test(message)) return fallback;
  return message;
}
