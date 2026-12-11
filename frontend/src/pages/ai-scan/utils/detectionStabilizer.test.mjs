import test from 'node:test';
import assert from 'node:assert/strict';

import { createState, deriveGuidance, iou, stabilize } from './detectionStabilizer.js';

const det = (x, y, w = 0.3, h = 0.3, extra = {}) => ({
  box_norm: { x, y, width: w, height: h }, valid: true, validation_status: 'READY', message: 'Ready', ...extra,
});
const run = (frames, options) => {
  let state = createState();
  let out;
  for (const frame of frames) {
    out = stabilize(state, frame, options);
    state = out.state;
  }
  return out;
};

test('iou of identical boxes is 1 and of disjoint boxes is 0', () => {
  assert.equal(iou({ x: 0, y: 0, width: 1, height: 1 }, { x: 0, y: 0, width: 1, height: 1 }), 1);
  assert.equal(iou({ x: 0, y: 0, width: 0.1, height: 0.1 }, { x: 0.5, y: 0.5, width: 0.1, height: 0.1 }), 0);
});

test('a detection seen in one frame only is pending, not a chicken', () => {
  const { stable, pending } = run([[det(0.1, 0.1)]]);
  assert.equal(stable.length, 0);
  assert.equal(pending, 1);
});

test('a one-frame extra box never becomes a second chicken', () => {
  const { stable } = run([
    [det(0.1, 0.1)],
    [det(0.1, 0.1), det(0.6, 0.6)], // spurious second box, one frame only
    [det(0.1, 0.1)],
    [det(0.1, 0.1)],
  ]);
  assert.equal(stable.length, 1);
});

test('a second chicken seen in consecutive frames does become stable', () => {
  const { stable } = run([
    [det(0.05, 0.1), det(0.6, 0.1)],
    [det(0.05, 0.1), det(0.6, 0.1)],
  ]);
  assert.equal(stable.length, 2);
});

test('a confirmed chicken survives brief misses and keeps its id', () => {
  const frames = [[det(0.1, 0.1)], [det(0.1, 0.1)]];
  const first = run(frames).stable[0].detection_id;
  const after = run([...frames, [], []]); // two missed frames (occlusion)
  assert.equal(after.stable.length, 1);
  assert.equal(after.stable[0].detection_id, first);
  const gone = run([...frames, [], [], []]); // third miss: dropped
  assert.equal(gone.stable.length, 0);
});

test('a moving bird keeps one id and the box is smoothed, not jumping', () => {
  const { stable } = run([[det(0.1, 0.1)], [det(0.12, 0.1)], [det(0.14, 0.1)]]);
  assert.equal(stable.length, 1);
  assert.equal(stable[0].detection_id, 1);
  assert.ok(stable[0].box_norm.x > 0.1 && stable[0].box_norm.x < 0.14);
});

test('guidance: single mode blocks only on STABLE multiples', () => {
  const latest = { guidance: { code: 'READY' } };
  const one = { detection_id: 1, valid: true };
  assert.equal(deriveGuidance('single', latest, [one], 1).can_capture, true); // extra box still pending
  assert.equal(deriveGuidance('single', latest, [one, { ...one, detection_id: 2 }], 0).code, 'MULTIPLE_DETECTED');
  assert.equal(deriveGuidance('multiple', latest, [one, { ...one, detection_id: 2 }], 0).can_capture, true);
});

test('guidance: empty vs pending vs quality pass-through', () => {
  assert.equal(deriveGuidance('single', {}, [], 0).code, 'NO_CHICKEN');
  assert.equal(deriveGuidance('single', {}, [], 2).code, 'CHECKING');
  const blur = { guidance: { code: 'HOLD_STEADY', message: 'x', can_capture: false } };
  assert.equal(deriveGuidance('single', blur, [{ valid: true }], 0).code, 'HOLD_STEADY');
  const bad = { detection_id: 1, valid: false, validation_status: 'PARTIALLY_VISIBLE', message: 'partly outside' };
  assert.equal(deriveGuidance('single', {}, [bad], 0).code, 'PARTIALLY_VISIBLE');
});

test('detections without a usable box are ignored', () => {
  const { stable, pending } = run([[{ valid: true }], [{ valid: true }]]);
  assert.equal(stable.length + pending, 0);
});

test('display box is smoothed alongside the model box and does not replace it', () => {
  const withShown = (x) => det(x, 0.1, 0.3, 0.3, { display_box_norm: { x: x - 0.02, y: 0.08, width: 0.34, height: 0.34 } });
  const { stable } = run([[withShown(0.1)], [withShown(0.1)]]);
  assert.equal(stable[0].box_norm.x, 0.1);
  assert.ok(stable[0].display_box_norm.width > stable[0].box_norm.width);
});
