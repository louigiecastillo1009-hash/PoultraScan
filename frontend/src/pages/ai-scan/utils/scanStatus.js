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

const STATUS = {
  READY: { label: 'Ready', tone: 'ok', glyph: '✓' },
  AI_CONFIRMED: { label: 'Chicken detected', tone: 'ok', glyph: '✓' },
  LOW_CONFIDENCE: { label: 'Not sure', tone: 'warn', glyph: '!' },
  PARTIALLY_VISIBLE: { label: 'Not fully in view', tone: 'warn', glyph: '!' },
  INSUFFICIENT_FRAMING: { label: 'Adjust camera', tone: 'warn', glyph: '!' },
  TOO_CLOSE: { label: 'Too close', tone: 'warn', glyph: '!' },
  TOO_FAR: { label: 'Too far', tone: 'warn', glyph: '!' },
  OBSTRUCTED: { label: 'Blocked', tone: 'bad', glyph: '✕' },
  COUNT_ONLY: { label: 'Too small to measure', tone: 'neutral', glyph: '#' },
};

export function statusInfo(code) {
  return STATUS[code] ?? { label: 'Not validated', tone: 'neutral', glyph: '?' };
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
