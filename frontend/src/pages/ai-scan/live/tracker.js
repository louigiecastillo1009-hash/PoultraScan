// Lightweight IoU / centroid tracker. Gives each chicken a stable TEMPORARY label ("Chicken 1" ... "Chicken 6")
// across live checks so the screen does not flicker or swap numbers. Labels are for the camera view only: they
// are NOT identities, are never saved, and the backend re-detects and numbers the final photo on its own.
//
// Pure and immutable: update() returns a new state and never touches the input.
import { iou } from './yolo.js';

export function createTracker() {
  return { tracks: [], tick: 0 };
}

const centre = (b) => [(b.nx1 + b.nx2) / 2, (b.ny1 + b.ny2) / 2];
const diag = (b) => Math.hypot(b.nx2 - b.nx1, b.ny2 - b.ny1);

function blend(oldBox, newBox, w) {
  const mix = (a, b) => a * (1 - w) + b * w;
  return {
    ...newBox,
    nx1: mix(oldBox.nx1, newBox.nx1), ny1: mix(oldBox.ny1, newBox.ny1),
    nx2: mix(oldBox.nx2, newBox.nx2), ny2: mix(oldBox.ny2, newBox.ny2),
  };
}

function smallestFreeLabel(used) {
  let label = 1;
  while (used.has(label)) label += 1;
  return label;
}

/**
 * detections: boxes with nx1..ny2 (0..1) and confidence. Returns {tracks, confirmed, state}.
 * `confirmed` = tracks seen in at least cfg.confirmHits checks and not currently missing: these are what the
 * screen shows and counts, so a one-frame false positive never appears and a one-frame miss never drops a bird.
 */
export function update(state, detections, cfg) {
  const prior = state.tracks.map((t) => ({ ...t }));
  const pairs = [];
  prior.forEach((t, ti) => detections.forEach((d, di) => {
    const score = iou({ x1: t.box.nx1, y1: t.box.ny1, x2: t.box.nx2, y2: t.box.ny2 },
      { x1: d.nx1, y1: d.ny1, x2: d.nx2, y2: d.ny2 });
    if (score >= cfg.iouMin) pairs.push({ ti, di, score });
  }));
  pairs.sort((a, b) => b.score - a.score);

  const takenTrack = new Set();
  const takenDet = new Set();
  const matches = [];
  for (const p of pairs) {
    if (takenTrack.has(p.ti) || takenDet.has(p.di)) continue;
    takenTrack.add(p.ti);
    takenDet.add(p.di);
    matches.push(p);
  }
  // Fallback for fast movement (no overlap): nearest centre within a fraction of the box diagonal.
  prior.forEach((t, ti) => {
    if (takenTrack.has(ti)) return;
    const [tx, ty] = centre(t.box);
    let best = null;
    detections.forEach((d, di) => {
      if (takenDet.has(di)) return;
      const [dx, dy] = centre(d);
      const dist = Math.hypot(dx - tx, dy - ty);
      if (dist <= cfg.centroidMaxDiagFraction * diag(t.box) && (!best || dist < best.dist)) best = { di, dist };
    });
    if (best) {
      takenTrack.add(ti);
      takenDet.add(best.di);
      matches.push({ ti, di: best.di });
    }
  });

  const next = [];
  const used = new Set();
  matches.forEach(({ ti, di }) => {
    const t = prior[ti];
    const box = blend(t.box, detections[di], cfg.smoothing);
    const [ox, oy] = centre(t.box);
    const [nx, ny] = centre(box);
    next.push({ ...t, box, hits: t.hits + 1, misses: 0, drift: Math.hypot(nx - ox, ny - oy) });
    used.add(t.label);
  });
  prior.forEach((t, ti) => {
    if (takenTrack.has(ti)) return;
    if (t.misses + 1 > cfg.maxMisses) return; // dropped; its label becomes free again
    next.push({ ...t, misses: t.misses + 1, drift: 0 });
    used.add(t.label);
  });
  detections.forEach((d, di) => {
    if (takenDet.has(di)) return;
    const label = smallestFreeLabel(used);
    used.add(label);
    next.push({ label, box: d, hits: 1, misses: 0, drift: 0 });
  });

  next.sort((a, b) => a.label - b.label);
  // A chicken hidden for a check or two (another bird in front, a blurred frame) stays on screen instead of
  // flickering off and back on; it is dropped for good after cfg.maxMisses.
  const confirmed = next.filter((t) => t.hits >= cfg.confirmHits && t.misses <= (cfg.displayMisses ?? 0));
  return { state: { tracks: next, tick: state.tick + 1 }, tracks: next, confirmed };
}
