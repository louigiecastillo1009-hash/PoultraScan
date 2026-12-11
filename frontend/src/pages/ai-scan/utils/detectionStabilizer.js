/**
 * Temporal stabilisation of live-camera detections (pure functions, no React, no timers).
 *
 * One validation frame is a noisy observation: a bird can be missed once, or an extra box can appear
 * for a single frame. A detection only becomes a "stable chicken" once it has been matched in
 * CONFIRM_HITS frames, and it survives MAX_MISSES missed frames (occlusion, motion blur). The count,
 * the drawn boxes and the capture guidance all come from the stable set, so they cannot disagree.
 *
 * Thresholds are experimental defaults chosen for ~1 validation frame per 1.5 s; they are exported
 * so they can be tuned from measured behaviour. Static uploaded photos never use this module.
 */

export const CONFIRM_HITS = 2; // frames a detection must be seen before it counts or blocks capture
export const MAX_MISSES = 2; // frames a confirmed chicken may be missing before it is dropped
export const MATCH_IOU = 0.3; // overlap needed to treat a new box as the same chicken
export const SMOOTHING = 0.6; // weight of the newest box when smoothing (1 = no smoothing)

export function iou(a, b) {
  const x1 = Math.max(a.x, b.x);
  const y1 = Math.max(a.y, b.y);
  const x2 = Math.min(a.x + a.width, b.x + b.width);
  const y2 = Math.min(a.y + a.height, b.y + b.height);
  const inter = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const union = a.width * a.height + b.width * b.height - inter;
  return union > 0 ? inter / union : 0;
}

function blend(previous, next, weight) {
  return {
    x: previous.x + (next.x - previous.x) * weight,
    y: previous.y + (next.y - previous.y) * weight,
    width: previous.width + (next.width - previous.width) * weight,
    height: previous.height + (next.height - previous.height) * weight,
  };
}

export function createState() {
  return { tracks: [], nextId: 1 };
}

/**
 * state:      { tracks, nextId } from createState()/the previous call (not mutated)
 * detections: backend detections of ONE frame, each with a normalised top-left `box_norm`
 * returns:    { state, stable, pending }
 *   stable  - confirmed chickens: stable id, smoothed box_norm, latest validation fields
 *   pending - number of seen-but-not-yet-confirmed detections
 */
export function stabilize(state, detections, options = {}) {
  const confirmHits = options.confirmHits ?? CONFIRM_HITS;
  const maxMisses = options.maxMisses ?? MAX_MISSES;
  const matchIou = options.matchIou ?? MATCH_IOU;
  const smoothing = options.smoothing ?? SMOOTHING;

  const usable = (detections ?? []).filter((d) => d?.box_norm && d.box_norm.width > 0 && d.box_norm.height > 0);
  const tracks = state.tracks.map((t) => ({ ...t, matched: false }));
  let nextId = state.nextId;

  // Greedy matching by descending IoU: each track and each detection is used at most once.
  const pairs = [];
  tracks.forEach((track, ti) => {
    usable.forEach((det, di) => {
      const overlap = iou(track.box, det.box_norm);
      if (overlap >= matchIou) pairs.push({ ti, di, overlap });
    });
  });
  pairs.sort((a, b) => b.overlap - a.overlap);
  const usedDetections = new Set();
  for (const { ti, di } of pairs) {
    if (tracks[ti].matched || usedDetections.has(di)) continue;
    tracks[ti].matched = true;
    usedDetections.add(di);
    tracks[ti].box = blend(tracks[ti].box, usable[di].box_norm, smoothing);
    const shown = usable[di].display_box_norm;
    if (shown) tracks[ti].shown = tracks[ti].shown ? blend(tracks[ti].shown, shown, smoothing) : { ...shown };
    tracks[ti].detection = usable[di];
    tracks[ti].hits += 1;
    tracks[ti].misses = 0;
  }

  const next = [];
  for (const track of tracks) {
    if (!track.matched) track.misses += 1;
    if (track.misses <= maxMisses) next.push(track);
  }
  usable.forEach((det, di) => {
    if (usedDetections.has(di)) return;
    next.push({ id: nextId++, box: { ...det.box_norm }, detection: det, shown: det.display_box_norm ? { ...det.display_box_norm } : null, hits: 1, misses: 0, matched: true });
  });

  const stable = next
    .filter((t) => t.hits >= confirmHits)
    .map((t) => ({ ...t.detection, detection_id: t.id, tracking_id: t.id, box_norm: t.box, ...(t.shown ? { display_box_norm: t.shown } : {}), stable: true }));
  const pending = next.filter((t) => t.hits < confirmHits).length;
  return { state: { tracks: next.map(({ matched, ...rest }) => rest), nextId }, stable, pending };
}

/**
 * Capture guidance from the stable set, using the same wording as the backend's guidance.
 * Image-quality problems (blur, lighting) come from the latest backend verdict unchanged.
 */
export function deriveGuidance(mode, latest, stable, pending) {
  const quality = latest?.guidance;
  if (quality && ['HOLD_STEADY', 'IMPROVE_LIGHTING'].includes(quality.code)) return quality;
  if (stable.length === 0) {
    if (pending > 0) return { code: 'CHECKING', message: 'Checking the view… hold steady.', can_capture: false };
    return { code: 'NO_CHICKEN', message: 'No chicken detected.', can_capture: false };
  }
  if (mode === 'single' && stable.length > 1) {
    return {
      code: 'MULTIPLE_DETECTED',
      message: `${stable.length} chickens detected. Use Multiple Chicken Scan, or frame one chicken.`,
      can_capture: false,
    };
  }
  if (!stable.some((d) => d.valid)) {
    const first = stable[0];
    return { code: first.validation_status, message: first.message, can_capture: false };
  }
  return { code: 'READY', message: 'Ready to scan.', can_capture: true };
}
