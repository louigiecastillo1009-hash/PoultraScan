// Camera verification state machine. Pure (no React, no timers) so every transition is unit-tested.
//
// One OBSERVATION arrives per live check (about every 1.5 s). The machine decides what the person
// sees and whether Capture is allowed, with hysteresis so the instruction does not flicker between
// "Move closer" / "Move farther away" / "Just right" and the capture button does not blink:
//   * a different instruction must be seen on HOLD consecutive checks before it replaces the one shown
//   * "Just right" needs 2 consecutive ready checks, "Ready to capture" needs 3
//   * a single bad check does not take away a ready state; two in a row do
// Capture is only ever enabled in the READY phase (or when live checking itself is down, in which
// case the final photo is still re-validated independently by the server before it is used).

export const PHASE = {
  SEARCHING: 'searching',         // no chicken yet / getting ready
  POSITIONING: 'positioning',     // chicken seen, framing needs a change
  QUALITY: 'quality',             // light or blur needs fixing
  MULTIPLE: 'multiple',           // more than one chicken in a single-chicken scan
  STABILIZING: 'stabilizing',     // framing good, holding steady
  READY: 'ready',
  PROCESSING: 'processing',       // final photo being checked
  FAILED: 'failed',               // final photo was not accepted / live checking down
};

export const TONE = { NEUTRAL: 'neutral', WARN: 'warn', OK: 'ok', BAD: 'bad' };

export const HOLD = 2;            // consecutive checks before an instruction changes
export const STABLE_AFTER = 2;    // consecutive ready checks -> "Just right. Hold steady."
export const READY_AFTER = 3;     // consecutive ready checks -> "Ready to capture."
export const LEAVE_READY_AFTER = 2;

const TEXT = {
  searching: 'Position the chicken inside the frame.',
  closer: 'Move closer.',
  farther: 'Move farther away.',
  whole: 'Keep the whole chicken visible.',
  steady: 'Hold the camera steady.',
  light: 'Find a brighter area.',
  single: 'Keep only one chicken in the frame.',
  justRight: 'Just right — Ready to capture.',
  ready: 'Ready to capture.',
  processing: 'Checking photo…',
  paused: 'Live checking paused. You can still capture.',
  starting: 'Getting ready…',
};

const want = (phase, tone, text) => ({ phase, tone, text, key: `${phase}|${text}` });

/** What a single live check asks for, before any smoothing. */
export function classify(obs) {
  if (!obs || obs.starting) return want(PHASE.SEARCHING, TONE.NEUTRAL, TEXT.starting);
  if (obs.moving) return want(PHASE.QUALITY, TONE.WARN, TEXT.steady);
  const { code, message, framing } = obs;
  switch (code) {
    case 'READY':
      return want(PHASE.READY, TONE.OK, TEXT.ready);
    case 'NO_CHICKEN':
    case 'CHECKING':
      return want(PHASE.SEARCHING, TONE.NEUTRAL, TEXT.searching);
    case 'HOLD_STEADY':
      return want(PHASE.QUALITY, TONE.WARN, TEXT.steady);
    case 'IMPROVE_LIGHTING':
      return want(PHASE.QUALITY, TONE.WARN, message || TEXT.light);
    case 'MULTIPLE_DETECTED':
      return want(PHASE.MULTIPLE, TONE.BAD, TEXT.single);
    case 'COUNT_UNCERTAIN':
      return want(PHASE.POSITIONING, TONE.WARN, message || 'Keep the chicken clear of other objects.');
    case 'TOO_FAR':
    case 'COUNT_ONLY':
      return want(PHASE.POSITIONING, TONE.WARN, TEXT.closer);
    case 'TOO_CLOSE':
      return want(PHASE.POSITIONING, TONE.WARN, TEXT.farther);
    case 'INSUFFICIENT_FRAMING':
      return want(PHASE.POSITIONING, TONE.WARN,
        framing === 'small' ? TEXT.closer : framing === 'large' ? TEXT.farther : TEXT.whole);
    case 'PARTIALLY_VISIBLE':
      return want(PHASE.POSITIONING, TONE.WARN, TEXT.whole);
    case 'OBSTRUCTED':
    case 'LOW_CONFIDENCE':
      return want(PHASE.POSITIONING, TONE.WARN, message || TEXT.whole);
    default:
      return want(PHASE.SEARCHING, TONE.NEUTRAL, TEXT.searching);
  }
}

export function initialView() {
  return { ...want(PHASE.SEARCHING, TONE.NEUTRAL, TEXT.starting), pendingKey: null, pending: 0, readyStreak: 0, badStreak: 0 };
}

const withCapture = (view) => ({ ...view, canCapture: view.phase === PHASE.READY });

/** Advance by one live check. Returns a new view; never mutates. */
export function step(view, obs) {
  const w = classify(obs);

  if (w.phase === PHASE.READY) {
    const readyStreak = view.readyStreak + 1;
    const next = { ...view, readyStreak, badStreak: 0, pendingKey: null, pending: 0 };
    if (readyStreak >= READY_AFTER) return withCapture({ ...next, ...want(PHASE.READY, TONE.OK, TEXT.ready) });
    if (readyStreak >= STABLE_AFTER) return withCapture({ ...next, ...want(PHASE.STABILIZING, TONE.OK, TEXT.justRight) });
    // First ready check: keep showing what was shown (it may still be a warning for one more check).
    return withCapture(next);
  }

  // A not-ready check.
  const inReady = view.phase === PHASE.READY || view.phase === PHASE.STABILIZING;
  const next = { ...view, readyStreak: 0 };
  if (inReady) {
    const badStreak = view.badStreak + 1;
    if (badStreak < LEAVE_READY_AFTER) return withCapture({ ...next, badStreak });   // one blip: keep the ready state
    return withCapture({ ...next, ...w, badStreak: 0, pendingKey: null, pending: 0 });
  }
  next.badStreak = 0;
  if (w.key === view.key) return withCapture({ ...next, pendingKey: null, pending: 0 });
  const pending = w.key === view.pendingKey ? view.pending + 1 : 1;
  if (pending >= HOLD) return withCapture({ ...next, ...w, pendingKey: null, pending: 0 });
  return withCapture({ ...next, pendingKey: w.key, pending });
}

/** Overrides that are not about the live frame itself. */
export function present(view, { capturing = false, captureError = null, liveDown = false, cameraError = false } = {}) {
  if (cameraError) return { phase: PHASE.FAILED, tone: TONE.BAD, text: '', canCapture: false };
  if (capturing) return { phase: PHASE.PROCESSING, tone: TONE.NEUTRAL, text: TEXT.processing, canCapture: false };
  if (captureError) return { phase: PHASE.FAILED, tone: TONE.BAD, text: captureError, canCapture: false };
  if (liveDown) return { phase: PHASE.FAILED, tone: TONE.WARN, text: TEXT.paused, canCapture: true };
  return { phase: view.phase, tone: view.tone, text: view.text, canCapture: Boolean(view.canCapture) };
}

export const GLYPH = { neutral: '', warn: '!', ok: '✓', bad: '✕' };
