// Tests for the browser-side live detection LOGIC (pure modules). They use synthetic boxes and frames; they do not
// run the ONNX model and say nothing about detection accuracy (see CHICKEN_COUNT_VALIDATION.md for that).
import test from 'node:test';
import assert from 'node:assert/strict';

import { AUTO_CAPTURE, DETECT, TRACK, QUALITY, MAX_GROUP, VERIFY_LIMIT, SINGLE_VERIFY_LIMIT } from './liveConfig.js';
import { decodeOutput, iou, letterboxParams, nms, rgbaToTensor } from './yolo.js';
import { createTracker, update } from './tracker.js';
import { boxProblems, createShown, evaluate, smooth } from './guidance.js';
import { createAutoCapture, step } from './autoCapture.js';

const FRAME = { width: 1920, height: 1080 };

// ------------------------------------------------------------------ yolo
test('letterbox geometry matches a 16:9 frame into 640 with centred padding', () => {
  const lb = letterboxParams(1920, 1080, 640);
  assert.equal(lb.newW, 640);
  assert.equal(lb.newH, 360);
  assert.equal(lb.padX, 0);
  assert.equal(lb.padY, 140);
  assert.ok(Math.abs(lb.scale - 640 / 1920) < 1e-9);
});

function fakeOutput(rows, n = 8400) {
  const out = new Float32Array(5 * n);
  rows.forEach(([cx, cy, w, h, s], i) => {
    out[i] = cx; out[n + i] = cy; out[2 * n + i] = w; out[3 * n + i] = h; out[4 * n + i] = s;
  });
  return out;
}

test('decodeOutput maps letterboxed boxes back to source pixels and normalised coordinates', () => {
  const lb = letterboxParams(1920, 1080, 640);
  // a box centred in the letterboxed image: 160x120 px at (320, 320)
  const out = fakeOutput([[320, 320, 160, 120, 0.9]]);
  const [b] = decodeOutput(out, 8400, lb, 1920, 1080, DETECT);
  assert.ok(Math.abs(b.x1 - (240 - 0) * 3) < 1e-6);        // (320-80-0)/ (1/3)
  assert.ok(Math.abs(b.y1 - (320 - 60 - 140) * 3) < 1e-6);
  assert.ok(Math.abs(b.nx1 - b.x1 / 1920) < 1e-9);
  assert.ok(Math.abs(b.confidence - 0.9) < 1e-6);       // float32 output
});

test('decodeOutput drops low-confidence candidates and does not truncate to six', () => {
  const lb = letterboxParams(640, 640, 640);
  const rows = [[100, 100, 60, 60, 0.3]];                    // below threshold
  for (let i = 0; i < 8; i += 1) rows.push([60 + (i % 4) * 150, 100 + Math.floor(i / 4) * 200, 90, 90, 0.9 - i * 0.01]);
  const boxes = decodeOutput(fakeOutput(rows), 8400, lb, 640, 640, DETECT);
  assert.equal(boxes.length, 8);                              // the six-chicken limit is NOT applied at detection
});

test('nms removes a duplicate but keeps two neighbouring birds', () => {
  const a = { x1: 0, y1: 0, x2: 100, y2: 100, confidence: 0.9 };
  const dup = { x1: 5, y1: 5, x2: 105, y2: 105, confidence: 0.8 };
  const neighbour = { x1: 90, y1: 0, x2: 190, y2: 100, confidence: 0.7 };
  assert.equal(nms([a, dup, neighbour], 0.5).length, 2);
  assert.ok(iou(a, neighbour) < 0.1);
});

test('rgbaToTensor writes planar RGB into the SAME reused buffer', () => {
  const size = 2;
  const target = new Float32Array(3 * size * size);
  const rgba = new Uint8ClampedArray([255, 0, 0, 255, 0, 255, 0, 255, 0, 0, 255, 255, 255, 255, 255, 255]);
  const returned = rgbaToTensor(rgba, size, target);
  assert.equal(returned, target);
  assert.deepEqual(Array.from(target.slice(0, 4)), [1, 0, 0, 1]);        // R plane
  assert.deepEqual(Array.from(target.slice(4, 8)), [0, 1, 0, 1]);        // G plane
  assert.deepEqual(Array.from(target.slice(8, 12)), [0, 0, 1, 1]);       // B plane
});

// ------------------------------------------------------------------ tracker
const det = (x, y, w = 0.2, h = 0.3, confidence = 0.9) => ({ nx1: x, ny1: y, nx2: x + w, ny2: y + h, confidence });

function run(frames) {
  let state = createTracker();
  const history = [];
  for (const detections of frames) {
    const out = update(state, detections, TRACK);
    state = out.state;
    history.push(out);
  }
  return history;
}

test('a chicken is confirmed only after consecutive sightings (a one-frame false positive never shows)', () => {
  const h = run([[det(0.1, 0.1)], []]);
  assert.equal(h[0].confirmed.length, 0);
  assert.equal(h[1].confirmed.length, 0);
});

test('labels stay stable while chickens move slightly and are numbered from 1', () => {
  const h = run([
    [det(0.05, 0.1), det(0.5, 0.1)],
    [det(0.06, 0.1), det(0.51, 0.1)],
    [det(0.07, 0.11), det(0.52, 0.1)],
  ]);
  const last = h.at(-1).confirmed;
  assert.deepEqual(last.map((t) => t.label), [1, 2]);
  assert.ok(last[0].box.nx1 < last[1].box.nx1);
});

test('a one-check miss does not drop a chicken or change its label', () => {
  const h = run([[det(0.1, 0.1)], [det(0.1, 0.1)], [], [det(0.11, 0.1)]]);
  assert.equal(h[3].confirmed.length, 1);
  assert.equal(h[3].confirmed[0].label, 1);
});

test('a chicken missing for longer than maxMisses is dropped and its label is reused', () => {
  const gone = Array.from({ length: TRACK.maxMisses + 1 }, () => []);
  const h = run([[det(0.1, 0.1)], [det(0.1, 0.1)], ...gone, [det(0.6, 0.5)], [det(0.6, 0.5)]]);
  assert.equal(h.at(-1).confirmed.length, 1);
  assert.equal(h.at(-1).confirmed[0].label, 1);
});

test('fast movement without box overlap still keeps the same label (centroid fallback)', () => {
  const h = run([[det(0.1, 0.1, 0.2, 0.3)], [det(0.1, 0.1, 0.2, 0.3)], [det(0.27, 0.1, 0.2, 0.3)]]);
  assert.equal(h.at(-1).tracks.length, 1);
  assert.equal(h.at(-1).tracks[0].label, 1);
});

test('two chickens never share a detection', () => {
  const h = run([[det(0.1, 0.1), det(0.6, 0.1)], [det(0.1, 0.1), det(0.6, 0.1)]]);
  const labels = h.at(-1).tracks.map((t) => t.label);
  assert.equal(new Set(labels).size, 2);
});

test('update never mutates its input state', () => {
  const s0 = createTracker();
  const snapshot = JSON.stringify(s0);
  update(s0, [det(0.1, 0.1)], TRACK);
  assert.equal(JSON.stringify(s0), snapshot);
});

// ------------------------------------------------------------------ guidance
function tracks(boxes) {
  return boxes.map((b, i) => ({ label: i + 1, hits: 5, misses: 0, drift: 0, box: b }));
}
const boxAt = (cx, cy, wFrac, hFrac) => ({
  nx1: cx - wFrac / 2, ny1: cy - hFrac / 2, nx2: cx + wFrac / 2, ny2: cy + hFrac / 2, confidence: 0.9,
});
const GOOD = { brightness: 120, motion: 1 };
const ev = (confirmed, metrics = GOOD) => evaluate({ confirmed, frame: FRAME, metrics });

test('no chicken -> point the camera at the chickens', () => {
  assert.equal(ev([]).message, 'Point your camera at the chickens');
});

test('lighting problems are reported before anything else', () => {
  assert.equal(ev(tracks([boxAt(0.5, 0.5, 0.3, 0.6)]), { brightness: 20, motion: 0 }).message, 'Improve the lighting');
  assert.equal(ev([], { brightness: 20, motion: 0 }).code, 'LOW_LIGHT');
});

test('movement -> hold camera steady (frame motion or track drift)', () => {
  assert.equal(ev(tracks([boxAt(0.5, 0.5, 0.3, 0.6)]), { brightness: 120, motion: 30 }).message, 'Hold the camera steady');
  const drifting = tracks([boxAt(0.5, 0.5, 0.3, 0.6)]);
  drifting[0].drift = QUALITY.maxTrackDrift + 0.05;
  assert.equal(ev(drifting).code, 'HOLD_STEADY');
});

test('a single well framed chicken is ready', () => {
  assert.equal(ev(tracks([boxAt(0.5, 0.5, 0.3, 0.7)])).message, 'Ready to scan');
});

test('too small -> move closer; too large -> move back; a bird at the edge is advisory only (capture still allowed)', () => {
  assert.equal(ev(tracks([boxAt(0.5, 0.5, 0.06, 0.15)])).message, 'Move a little closer');
  assert.equal(ev(tracks([boxAt(0.5, 0.5, 0.5, 0.97)])).code, 'MOVE_BACK');
  const edge = ev(tracks([boxAt(0.05, 0.5, 0.2, 0.5)]));
  assert.equal(edge.code, 'KEEP_VISIBLE');
  assert.equal(edge.ready, true);                      // the backend judges how much of the bird is visible, not the live camera
});

test('size bands follow the group size (proxy for the proposed 1 m / 1.5 m / 2 m targets, not a distance)', () => {
  // the same box that is fine for one chicken is "too small" for a single bird? no: it is fine for 4-6 birds
  const small = (n) => tracks(Array.from({ length: n }, (_, i) => boxAt(0.12 + (i % 6) * 0.15, 0.5, 0.09, 0.22)));
  assert.equal(ev(small(1)).code, 'MOVE_CLOSER');
  assert.equal(ev(small(5)).code, 'READY');
});

test('overlapping chickens -> keep chickens separated', () => {
  const t = tracks([boxAt(0.4, 0.5, 0.25, 0.6), boxAt(0.5, 0.5, 0.25, 0.6)]);
  assert.equal(ev(t).message, 'Give chickens more space');
});

test('a frame too crowded to verify asks for a smaller group and is never ready', () => {
  const crowd = tracks(Array.from({ length: VERIFY_LIMIT + 1 }, (_, i) => boxAt(0.04 + i * 0.07, 0.5, 0.06, 0.4)));
  const g = ev(crowd);
  assert.equal(g.code, 'TOO_MANY');
  assert.equal(g.message, `Scan up to ${MAX_GROUP} chickens at a time.`);
  assert.equal(g.ready, false);
});

test('six chickens and a bucket (seven candidates) still allow a verification capture', () => {
  const seven = tracks(Array.from({ length: 7 }, (_, i) => boxAt(0.1 + (i % 4) * 0.22, 0.3 + Math.floor(i / 4) * 0.4, 0.14, 0.3)));
  const g = ev(seven);
  assert.equal(g.code, 'NEEDS_VERIFICATION');
  assert.equal(g.message, 'Some detections need verification');
  assert.equal(g.ready, true);                         // the BACKEND decides whether the verified count is too many
});

test('exactly six separated chickens can be ready', () => {
  const six = tracks(Array.from({ length: 6 }, (_, i) => boxAt(0.2 + (i % 3) * 0.3, 0.3 + Math.floor(i / 3) * 0.4, 0.2, 0.28)));
  assert.equal(ev(six).code, 'READY');
});

// ------------------------------------------------------------------ auto capture
const cfg = { holdMs: 1500, rearmAfterMs: 1000 };
function drive(observations, initial = createAutoCapture()) {
  let state = initial;
  return observations.map((obs) => {
    const out = step(state, { busy: false, auto: true, ...obs }, cfg);
    state = out.state;
    return out;
  });
}

test('auto mode off never fires, however ready the scene is', () => {
  const out = drive(Array.from({ length: 10 }, (_, i) => ({ auto: false, ready: true, count: 3, now: i * 500 })));
  assert.ok(out.every((o) => !o.fire));
});

test('fires once after the ready window and not before', () => {
  const out = drive([0, 500, 1000, 1400, 1500, 2000, 2500].map((now) => ({ ready: true, count: 2, now })));
  assert.deepEqual(out.map((o) => o.fire), [false, false, false, false, true, false, false]);
});

test('a change in chicken count or losing ready resets the hold window', () => {
  const out = drive([
    { ready: true, count: 2, now: 0 }, { ready: true, count: 2, now: 1000 },
    { ready: true, count: 3, now: 1400 }, { ready: true, count: 3, now: 2500 }, { ready: true, count: 3, now: 2900 },
  ]);
  assert.deepEqual(out.map((o) => o.fire), [false, false, false, false, true]);
  const lost = drive([
    { ready: true, count: 2, now: 0 }, { ready: false, count: 2, now: 800 }, { ready: true, count: 2, now: 900 },
    { ready: true, count: 2, now: 2000 },
  ]);
  assert.ok(lost.every((o) => !o.fire));
});

test('never fires while a capture or analysis is busy', () => {
  const out = drive(Array.from({ length: 6 }, (_, i) => ({ ready: true, count: 2, now: i * 500, busy: true })));
  assert.ok(out.every((o) => !o.fire));
});

test('does not repeat-capture while the scene stays ready; re-arms only after it stops being ready', () => {
  const times = [0, 800, 1600, 2400, 3200, 4000, 4800];
  const stays = drive(times.map((now) => ({ ready: true, count: 2, now })));
  assert.equal(stays.filter((o) => o.fire).length, 1);

  const afterFire = stays[2].state;                          // fired here
  const out = drive([
    { ready: false, count: 0, now: 3000 }, { ready: false, count: 0, now: 4100 },     // lost for >= 1 s: re-armed
    { ready: true, count: 2, now: 4200 }, { ready: true, count: 2, now: 5800 },       // a fresh window
  ], afterFire);
  assert.deepEqual(out.map((o) => o.fire), [false, false, false, true]);
});

test('a brief interruption after a capture does not re-arm', () => {
  const fired = drive([{ ready: true, count: 2, now: 0 }, { ready: true, count: 2, now: 1600 }]).at(-1).state;
  const out = drive([{ ready: false, count: 0, now: 1700 }, { ready: true, count: 2, now: 2000 }, { ready: true, count: 2, now: 4000 }], fired);
  assert.ok(out.every((o) => !o.fire));
});

test('hold window is within the specified 1-2 second range', () => {
  assert.ok(AUTO_CAPTURE.holdMs >= 1000 && AUTO_CAPTURE.holdMs <= 2000);
});

// ------------------------------------------------------------------ single mode + message smoothing
test('single-chicken mode asks for one chicken when two are confirmed', () => {
  const two = tracks([boxAt(0.25, 0.5, 0.25, 0.6), boxAt(0.75, 0.5, 0.25, 0.6)]);
  assert.equal(evaluate({ confirmed: two, frame: FRAME, metrics: GOOD, maxGroup: 1 }).code, 'NEEDS_VERIFICATION');
  const crowd = tracks(Array.from({ length: SINGLE_VERIFY_LIMIT + 1 }, (_, i) => boxAt(0.15 + i * 0.22, 0.5, 0.18, 0.6)));
  const g = evaluate({ confirmed: crowd, frame: FRAME, metrics: GOOD, maxGroup: 1 });
  assert.equal(g.code, 'TOO_MANY_SINGLE');
  assert.equal(g.message, 'Keep only one chicken in the frame');
});

test('the shown instruction changes only after consecutive agreeing checks, except urgent ones', () => {
  const ready = { code: 'READY', message: 'Ready to scan' };
  const closer = { code: 'MOVE_CLOSER', message: 'Move closer' };
  let s = smooth(createShown(), ready);
  s = smooth(s, closer);                       // one blip: still "Ready to scan"
  assert.equal(s.shown.code, 'READY');
  s = smooth(s, ready);                        // back to ready: pending cleared
  s = smooth(s, closer);
  s = smooth(s, closer);                       // two in a row: changes
  assert.equal(s.shown.code, 'MOVE_CLOSER');
  const urgent = smooth(smooth(createShown(), ready), { code: 'TOO_MANY', message: 'Scan up to 6 chickens at a time.' });
  assert.equal(urgent.shown.code, 'TOO_MANY'); // immediate
});

// ------------------------------------------------------------------ provisional candidates, readiness, tracking
test('one cut-off box among several is a problem of that box, not of the whole scene', () => {
  const t = tracks([boxAt(0.2, 0.5, 0.2, 0.5), boxAt(0.5, 0.5, 0.2, 0.5), boxAt(0.8, 0.5, 0.2, 0.5), boxAt(0.95, 0.5, 0.2, 0.5)]);
  const g = ev(t);
  assert.equal(g.code, 'KEEP_VISIBLE');
  assert.equal(g.ready, true);                         // a likely false positive at the edge must not block capture
  assert.deepEqual(g.boxProblems, { 4: 'cut' });       // ...and only that box carries a warning
});

test('when most boxes touch the edge the frame is only advised to keep them in view (capture is not blocked)', () => {
  const t = tracks([boxAt(0.05, 0.5, 0.2, 0.5), boxAt(0.5, 0.5, 0.2, 0.5), boxAt(0.95, 0.5, 0.2, 0.5)].map((b, i) => (i === 1 ? b : b)));
  t.push(...tracks([boxAt(0.5, 0.97, 0.2, 0.2)]).map((x) => ({ ...x, label: 4 })));
  const g = ev(t);
  assert.equal(g.code, 'KEEP_VISIBLE');
  assert.equal(g.ready, true);
});

test('overlapping neighbours in a huddle are advisory, not a refusal', () => {
  const t = tracks([boxAt(0.1, 0.5, 0.14, 0.45), boxAt(0.26, 0.5, 0.14, 0.45), boxAt(0.5, 0.5, 0.14, 0.45),
    boxAt(0.58, 0.5, 0.14, 0.45), boxAt(0.85, 0.5, 0.14, 0.45)]);
  const g = ev(t);
  assert.equal(g.code, 'GIVE_SPACE');                  // two of five overlap: a hint, not a refusal (real birds huddle)
  assert.equal(g.ready, true);
  assert.deepEqual(Object.keys(g.boxProblems).sort(), ['3', '4']);
});

test('boxProblems flags nothing for well separated, fully visible chickens', () => {
  assert.deepEqual(boxProblems(tracks([boxAt(0.25, 0.5, 0.2, 0.5), boxAt(0.7, 0.5, 0.2, 0.5)])), {});
});

test('a verified-chicken claim is never made live: guidance has no verified state', () => {
  const codes = new Set();
  for (let n = 0; n <= VERIFY_LIMIT + 1; n += 1) {
    const t = tracks(Array.from({ length: n }, (_, i) => boxAt(0.06 + (i % 6) * 0.15, 0.3 + Math.floor(i / 6) * 0.4, 0.12, 0.3)));
    codes.add(ev(t).code);
  }
  for (const code of codes) assert.ok(!/VERIFIED/.test(code), code);
});

test('a stationary object that is detected on every frame stays a provisional candidate', () => {
  let state = createTracker();
  let out;
  for (let i = 0; i < 40; i += 1) { out = update(state, [det(0.4, 0.4, 0.2, 0.3)], TRACK); state = out.state; }
  const g = ev(out.confirmed);
  assert.equal(out.confirmed.length, 1);
  assert.notEqual(g.code, 'VERIFIED');                 // stability is not identity: only the backend can verify
  assert.equal(out.confirmed[0].verified, undefined);
});

test('a chicken hidden for one check stays on screen; after longer it disappears and its label is kept for a while', () => {
  const h = run([[det(0.1, 0.1)], [det(0.1, 0.1)], [], []]);
  assert.equal(h[2].confirmed.length, 1);              // one missed check: still shown (no flicker)
  assert.equal(h[3].confirmed.length, 0);              // two missed checks: not shown, never counted
  assert.equal(h[3].tracks.length, 1);                 // but remembered, so it comes back with the same label
  const back = run([[det(0.1, 0.1)], [det(0.1, 0.1)], [], [], [det(0.1, 0.1)]]);
  assert.equal(back[4].confirmed[0].label, 1);
});

test('a chicken that leaves the frame is dropped and not counted for ever', () => {
  const gone = Array.from({ length: TRACK.maxMisses + 2 }, () => []);
  const h = run([[det(0.1, 0.1)], [det(0.1, 0.1)], ...gone]);
  assert.equal(h.at(-1).tracks.length, 0);
  assert.equal(h.at(-1).confirmed.length, 0);
});
