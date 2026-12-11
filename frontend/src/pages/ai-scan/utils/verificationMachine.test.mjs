import test from 'node:test';
import assert from 'node:assert/strict';

import { PHASE, TONE, classify, initialView, present, step } from './verificationMachine.js';

const run = (obsList, view = initialView()) => obsList.reduce((v, o) => step(v, o), view);
const READY = { code: 'READY' };

test('the required instructions for each situation', () => {
  assert.equal(classify({ code: 'NO_CHICKEN' }).text, 'Position the chicken inside the frame.');
  assert.equal(classify({ code: 'TOO_FAR' }).text, 'Move closer.');
  assert.equal(classify({ code: 'TOO_CLOSE' }).text, 'Move farther away.');
  assert.equal(classify({ code: 'PARTIALLY_VISIBLE' }).text, 'Keep the whole chicken inside the frame.');
  assert.equal(classify({ code: 'IMPROVE_LIGHTING', message: 'Find a brighter area.' }).text, 'Find a brighter area.');
  assert.equal(classify({ code: 'HOLD_STEADY' }).text, 'Hold the camera steady.');
  assert.equal(classify({ code: 'MULTIPLE_DETECTED' }).text, 'Keep only one chicken in the frame.');
  assert.equal(classify({ code: 'READY' }).text, 'Ready to capture.');
});

test('framing hints say closer / farther from the picture, never a distance', () => {
  assert.equal(classify({ code: 'INSUFFICIENT_FRAMING', framing: 'small' }).text, 'Move closer.');
  assert.equal(classify({ code: 'INSUFFICIENT_FRAMING', framing: 'large' }).text, 'Move farther away.');
  assert.equal(classify({ code: 'INSUFFICIENT_FRAMING' }).text, 'Keep the whole chicken inside the frame.');
  for (const code of ['TOO_FAR', 'TOO_CLOSE', 'INSUFFICIENT_FRAMING', 'COUNT_ONLY']) {
    assert.doesNotMatch(classify({ code, framing: 'small' }).text, /\d|cm|metre|meter/i);
  }
});

test('tones: neutral searching, yellow positioning/quality, red blocking, green ready', () => {
  assert.equal(classify({ code: 'NO_CHICKEN' }).tone, TONE.NEUTRAL);
  assert.equal(classify({ code: 'TOO_FAR' }).tone, TONE.WARN);
  assert.equal(classify({ code: 'HOLD_STEADY' }).tone, TONE.WARN);
  assert.equal(classify({ code: 'MULTIPLE_DETECTED' }).tone, TONE.BAD);
  assert.equal(classify({ code: 'READY' }).tone, TONE.OK);
});

test('a one-check flip does not change the instruction (no flicker)', () => {
  let v = run([{ code: 'TOO_FAR' }, { code: 'TOO_FAR' }]);
  assert.equal(v.text, 'Move closer.');
  v = step(v, { code: 'TOO_CLOSE' });          // one noisy frame
  assert.equal(v.text, 'Move closer.');
  v = step(v, { code: 'TOO_FAR' });            // back: still the same, pending cleared
  assert.equal(v.text, 'Move closer.');
  v = run([{ code: 'TOO_CLOSE' }, { code: 'TOO_CLOSE' }], v);   // two in a row: now it changes
  assert.equal(v.text, 'Move farther away.');
});

test('alternating far/close/far/close never settles on a changing message', () => {
  let v = run([{ code: 'TOO_FAR' }, { code: 'TOO_FAR' }]);
  const seen = new Set();
  for (let i = 0; i < 10; i += 1) {
    v = step(v, { code: i % 2 ? 'TOO_CLOSE' : 'TOO_FAR' });
    seen.add(v.text);
  }
  assert.deepEqual([...seen], ['Move closer.']);
});

test('ready needs consecutive good checks: Just right, then Ready to capture', () => {
  let v = run([{ code: 'TOO_FAR' }, { code: 'TOO_FAR' }]);
  v = step(v, READY);
  assert.equal(v.canCapture, false);
  assert.equal(v.text, 'Move closer.');             // first ready check is not enough
  v = step(v, READY);
  assert.equal(v.phase, PHASE.STABILIZING);
  assert.equal(v.text, 'Just right. Hold steady.');
  assert.equal(v.tone, TONE.OK);
  assert.equal(v.canCapture, false);               // not yet
  v = step(v, READY);
  assert.equal(v.phase, PHASE.READY);
  assert.equal(v.text, 'Ready to capture.');
  assert.equal(v.canCapture, true);
});

test('the capture button does not blink on a single bad check, but leaves ready after two', () => {
  let v = run([READY, READY, READY]);
  assert.equal(v.canCapture, true);
  v = step(v, { code: 'NO_CHICKEN' });             // one dropped frame
  assert.equal(v.canCapture, true);
  assert.equal(v.phase, PHASE.READY);
  v = step(v, READY);                              // recovered: streak of bad resets
  v = step(v, { code: 'NO_CHICKEN' });
  assert.equal(v.canCapture, true);
  v = step(v, { code: 'NO_CHICKEN' });             // second bad in a row
  assert.equal(v.canCapture, false);
  assert.equal(v.text, 'Position the chicken inside the frame.');
});

test('capture is enabled only in the ready phase', () => {
  for (const code of ['NO_CHICKEN', 'TOO_FAR', 'TOO_CLOSE', 'PARTIALLY_VISIBLE', 'HOLD_STEADY', 'MULTIPLE_DETECTED']) {
    const v = run([{ code }, { code }, { code }, { code }]);
    assert.equal(v.canCapture, false, code);
  }
});

test('camera movement is shown as hold steady and never as ready', () => {
  const v = run([{ code: 'READY', moving: true }, { code: 'READY', moving: true }, { code: 'READY', moving: true }]);
  assert.equal(v.text, 'Hold the camera steady.');
  assert.equal(v.canCapture, false);
});

test('multiple chickens block in a single scan (red) and recover when one leaves', () => {
  let v = run([{ code: 'MULTIPLE_DETECTED' }, { code: 'MULTIPLE_DETECTED' }]);
  assert.equal(v.phase, PHASE.MULTIPLE);
  assert.equal(v.tone, TONE.BAD);
  v = run([READY, READY, READY], v);
  assert.equal(v.canCapture, true);
});

test('processing, capture errors and live-checking outages are presented without stale ready state', () => {
  const ready = run([READY, READY, READY]);
  assert.equal(present(ready, { capturing: true }).canCapture, false);
  assert.equal(present(ready, { capturing: true }).text, 'Checking photo…');
  const failed = present(ready, { captureError: 'No chicken found. Try another photo.' });
  assert.equal(failed.phase, PHASE.FAILED);
  assert.equal(failed.tone, TONE.BAD);
  assert.equal(failed.canCapture, false);
  const down = present(ready, { liveDown: true });
  assert.equal(down.canCapture, true);              // the final photo is still validated independently
  assert.match(down.text, /still capture/);
  assert.equal(present(ready, { cameraError: true }).canCapture, false);
});

test('a fresh start is neutral and cannot capture', () => {
  const v = initialView();
  assert.equal(v.tone, TONE.NEUTRAL);
  assert.equal(v.canCapture, undefined);
  assert.equal(present(v).canCapture, false);
});
