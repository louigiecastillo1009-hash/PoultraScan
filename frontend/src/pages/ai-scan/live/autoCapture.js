// Auto-capture state machine. Pure: feed it one observation per live check, it says when to fire.
//
// Rules (all enforced here, so they are unit-tested rather than scattered through the UI):
//   * nothing fires until the person turns automatic mode on (`auto`)
//   * "Ready" must hold continuously for `holdMs` with the SAME chicken count (a changing scene resets the clock)
//   * never fires while a capture/analysis is `busy`
//   * fires ONCE; it re-arms only after the scene has stopped being ready for `rearmAfterMs`
//     (so a rejected photo or a slow user cannot cause a burst of repeated captures)
// The manual Capture button is independent of this machine and always remains the fallback.

export function createAutoCapture() {
  return { phase: 'off', readySince: null, count: null, lostSince: null };
}

export const PHASES = { OFF: 'off', ARMED: 'armed', HOLDING: 'holding', FIRED: 'fired' };

/**
 * obs: {auto, ready, count, busy, now}. cfg: {holdMs, rearmAfterMs}.
 * Returns {state, fire, progress} where progress is 0..1 of the hold window (for an optional progress ring).
 */
export function step(state, obs, cfg) {
  const { auto, ready, count, busy, now } = obs;
  if (!auto) return { state: createAutoCapture(), fire: false, progress: 0 };

  if (state.phase === PHASES.FIRED) {
    if (ready && !busy) return { state: { ...state, lostSince: null }, fire: false, progress: 0 };
    const lostSince = state.lostSince ?? now;
    if (now - lostSince >= cfg.rearmAfterMs && !busy) {
      return { state: { phase: PHASES.ARMED, readySince: null, count: null, lostSince: null }, fire: false, progress: 0 };
    }
    return { state: { ...state, lostSince }, fire: false, progress: 0 };
  }

  if (!ready || busy) {
    return { state: { phase: PHASES.ARMED, readySince: null, count: null, lostSince: null }, fire: false, progress: 0 };
  }

  const sameScene = state.phase === PHASES.HOLDING && state.count === count;
  const readySince = sameScene ? state.readySince : now;
  const elapsed = now - readySince;
  if (elapsed >= cfg.holdMs) {
    return { state: { phase: PHASES.FIRED, readySince, count, lostSince: null }, fire: true, progress: 1 };
  }
  return {
    state: { phase: PHASES.HOLDING, readySince, count, lostSince: null },
    fire: false,
    progress: Math.min(1, elapsed / cfg.holdMs),
  };
}
