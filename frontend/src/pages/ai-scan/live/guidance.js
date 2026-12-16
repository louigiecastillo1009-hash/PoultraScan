// Turns confirmed tracks + cheap frame measurements into ONE instruction for the farmer.
// Pure and config-driven (wording and thresholds come from liveConfig). Priority order puts the cause the
// farmer can fix first: light, then steadiness, then the group, then distance/framing, then spacing.
import { MAX_GROUP, GUIDANCE, MESSAGE_HOLD, QUALITY, CAPTURE_CODES, SINGLE_VERIFY_LIMIT, VERIFY_LIMIT } from './liveConfig.js';
import { iou, overlapShare } from './yolo.js';

const box = (t) => ({ x1: t.box.nx1, y1: t.box.ny1, x2: t.box.nx2, y2: t.box.ny2 });

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = sorted.length >> 1;
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

export function sizeBandFor(count, quality = QUALITY) {
  return quality.sizeBands.find((band) => count <= band.upTo) ?? quality.sizeBands[quality.sizeBands.length - 1];
}

const result = (code, extra = {}) => ({
  code, message: GUIDANCE[code].text, tone: GUIDANCE[code].tone,
  ready: CAPTURE_CODES.includes(code),            // allowed to capture for BACKEND verification (not "measurable")
  boxProblems: {}, ...extra,
});

/** Individual problems: a box cut by the frame edge, or heavily overlapped. Keyed by the temporary chicken label. */
export function boxProblems(confirmed, quality = QUALITY) {
  const m = quality.edgeMargin;
  const problems = {};
  for (const t of confirmed) {
    if (t.box.nx1 <= m || t.box.ny1 <= m || t.box.nx2 >= 1 - m || t.box.ny2 >= 1 - m) problems[t.label] = 'cut';
  }
  for (let i = 0; i < confirmed.length; i += 1) {
    for (let j = i + 1; j < confirmed.length; j += 1) {
      const a = box(confirmed[i]);
      const b = box(confirmed[j]);
      if (iou(a, b) > quality.maxOverlapIou || overlapShare(a, b) > quality.maxOverlapShare) {
        problems[confirmed[i].label] ??= 'crowded';
        problems[confirmed[j].label] ??= 'crowded';
      }
    }
  }
  return problems;
}

/**
 * confirmed: tracker output (PROVISIONAL candidates, never verified chickens). frame: {width, height}.
 * metrics: {brightness, motion|null}. Returns {code, message, tone, ready, count, boxProblems}.
 *
 * Responsibilities are kept apart:
 *   scene   light, steadiness, how many candidates, typical size  -> ONE message for the whole frame
 *   box     cut off / overlapping                                  -> shown on that box only
 * Neither says anything about whether an object is a chicken (the backend decides that after capture) or whether
 * it can be measured. A few candidates beyond six are a verification case, not a refusal: one of them may be a bucket.
 * Never claims a distance: size is judged in the image only.
 */
export function evaluate({ confirmed, frame, metrics = {}, maxGroup = MAX_GROUP, quality = QUALITY }) {
  const count = confirmed.length;
  const brightness = metrics.brightness;
  const lit = brightness == null || (brightness >= quality.minBrightness && brightness <= quality.maxBrightness);

  if (!lit) return result('LOW_LIGHT', { count });
  if (count === 0) return result('NO_CHICKEN', { count });

  const moving = (metrics.motion != null && metrics.motion > quality.maxFrameMotion)
    || confirmed.some((t) => (t.drift ?? 0) > quality.maxTrackDrift);
  if (moving) return result('HOLD_STEADY', { count });

  const verifyLimit = maxGroup === 1 ? SINGLE_VERIFY_LIMIT : VERIFY_LIMIT;
  if (count > verifyLimit) return result(maxGroup === 1 ? 'TOO_MANY_SINGLE' : 'TOO_MANY', { count });

  const problems = boxProblems(confirmed, quality);
  const cut = Object.values(problems).filter((p) => p === 'cut').length;
  const crowded = Object.values(problems).filter((p) => p === 'crowded').length;
  const extra = { count, boxProblems: problems };

  // Typical size is judged for the chickens that can be scanned: candidates beyond the group size are not allowed to
  // move the distance band (a bucket must not change what "close enough" means).
  const shortSide = Math.min(frame.width, frame.height);
  const longSides = confirmed.map((t) =>
    Math.max((t.box.nx2 - t.box.nx1) * frame.width, (t.box.ny2 - t.box.ny1) * frame.height) / shortSide);
  const typical = median(longSides);
  const band = sizeBandFor(Math.min(count, maxGroup), quality);

  // Edge contact is ADVISORY here (KEEP_VISIBLE still allows capture): a box touching the border says where the bird is,
  // not how much of it is missing, and the backend decides with its own evidence. Only distance blocks capture.
  if (typical < band.min) return result('MOVE_CLOSER', { ...extra, typical });
  if (typical > band.max) return result('MOVE_BACK', { ...extra, typical });
  if (crowded / count >= quality.problemShareBlock) return result('KEEP_SEPARATED', extra);

  if (count > maxGroup) return result('NEEDS_VERIFICATION', { ...extra, typical });
  if (cut > 0) return result('KEEP_VISIBLE', { ...extra, typical });
  if (crowded > 0) return result('GIVE_SPACE', { ...extra, typical });
  return result('READY', { ...extra, typical });
}

export function createShown() {
  return { shown: null, pendingCode: null, pending: 0 };
}

/**
 * Debounce the instruction: a different code replaces the shown one only after MESSAGE_HOLD consecutive checks.
 * Safety exception: leaving READY is immediate for blocking problems (too many chickens, low light), so the screen
 * never says "Ready" while the scene is clearly not.
 */
export function smooth(state, guidance, hold = MESSAGE_HOLD) {
  if (!state.shown) return { shown: guidance, pendingCode: null, pending: 0 };
  if (guidance.code === state.shown.code) return { shown: guidance, pendingCode: null, pending: 0 };
  const urgent = guidance.code === 'TOO_MANY' || guidance.code === 'TOO_MANY_SINGLE' || guidance.code === 'LOW_LIGHT';
  const pending = guidance.code === state.pendingCode ? state.pending + 1 : 1;
  if (urgent || pending >= hold) return { shown: guidance, pendingCode: null, pending: 0 };
  return { shown: state.shown, pendingCode: guidance.code, pending };
}
