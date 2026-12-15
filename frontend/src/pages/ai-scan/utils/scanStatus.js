// Shared vocabulary for validation statuses (matches backend scan_cv.validation).
// Colour is never the only signal: every status has a text label and a glyph.

export const SCAN_MODES = {
  single: {
    id: 'single',
    title: 'Single chicken scan',
    short: 'Single chicken',
    distance: '1 m',
    description:
      'One chicken, checked for framing, sharpness and lighting before capture. Best for the most reliable result.',
  },
  multiple: {
    id: 'multiple',
    title: 'Multiple chicken scan',
    short: 'Up to 6 chickens',
    distance: '2 m',
    description:
      'Detect several chickens in one photo. Each is validated on its own, and only ready chickens are analyzed.',
  },
};

// `scene: true` marks a framing problem that applies to the whole picture (too far, too close, small boxes). It is
// explained ONCE by the camera instruction, so the box itself stays quiet instead of repeating "Adjust camera" on
// every chicken. Only problems of one particular chicken (cut off, covered) keep a label on that box.
const STATUS = {
  READY: { label: 'Ready', tone: 'ok', glyph: '✓' },
  AI_CONFIRMED: { label: 'Chicken detected', tone: 'ok', glyph: '✓' },
  // A live box is a CANDIDATE: nothing has verified it is a chicken (a bucket or a stand can look like one).
  PROVISIONAL: { label: 'Possible chicken', tone: 'neutral', glyph: '', quiet: true },
  LOW_CONFIDENCE: { label: 'Not sure', tone: 'warn', glyph: '!', scene: true },
  PARTIALLY_VISIBLE: { label: 'Not fully in view', tone: 'warn', glyph: '!' },
  INSUFFICIENT_FRAMING: { label: 'Adjust camera', tone: 'warn', glyph: '!', scene: true },
  TOO_CLOSE: { label: 'Too close', tone: 'warn', glyph: '!', scene: true },
  TOO_FAR: { label: 'Too far', tone: 'warn', glyph: '!', scene: true },
  OBSTRUCTED: { label: 'Blocked', tone: 'bad', glyph: '✕' },
  CROWDED: { label: 'Overlapping', tone: 'warn', glyph: '!' },
  COUNT_ONLY: { label: 'Too small to measure', tone: 'neutral', glyph: '#', scene: true },
  // The backend could not finish THIS chicken (technical failure, not a capture problem); the others are kept.
  ASSESSMENT_ERROR: { label: 'Could not finish', tone: 'warn', glyph: '!' },
};

export function statusInfo(code) {
  return STATUS[code] ?? { label: 'Not validated', tone: 'neutral', glyph: '?' };
}

/**
 * How a box is DRAWN. Scene-level framing statuses draw as a quiet neutral box (the one camera instruction already
 * says what to change); individual problems keep their label; everything else is unchanged.
 */
export function boxDisplay(code) {
  const info = statusInfo(code);
  return info.scene ? { ...info, tone: 'neutral', quiet: true } : info;
}

/** Live frames: a box is never "ready" or "detected", only a candidate, plus an individual problem when it has one. */
export function liveBoxStatus(code) {
  if (code === 'PARTIALLY_VISIBLE' || code === 'OBSTRUCTED') return code === 'OBSTRUCTED' ? 'CROWDED' : code;
  return code === 'CROWDED' ? code : 'PROVISIONAL';
}

// Classes use theme tokens (success / warn / critical) from index.css.
export const TONE_CLASSES = {
  ok: { box: 'border-success', chip: 'bg-success text-white' },
  warn: { box: 'border-gold', chip: 'bg-gold text-ink' },
  bad: { box: 'border-critical', chip: 'bg-critical text-white' },
  neutral: { box: 'border-cream/60', chip: 'bg-ink/70 text-cream' },
};

export const WEIGHT_METHOD_LABELS = {
  user_measured: 'Weighed on a scale',
  calibrated_regression: 'Estimated from measurements',
  legacy_visual: 'Estimated by AI \u2014 not measured',
};
