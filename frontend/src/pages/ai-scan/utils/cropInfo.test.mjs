import test from 'node:test';
import assert from 'node:assert/strict';

import { cropFraction, defaultFill } from './cropInfo.js';

const close = (a, b, eps = 1e-3) => assert.ok(Math.abs(a - b) < eps, `${a} != ${b}`);

test('same aspect ratio hides nothing', () => {
  close(cropFraction(1920, 1080, 1280, 720), 0);
  assert.equal(defaultFill(1920, 1080, 1280, 720), true);
});

test('a 16:9 feed in a portrait phone screen hides most of the frame', () => {
  close(cropFraction(360, 640, 1920, 1080), 0.684);
  assert.equal(defaultFill(360, 640, 1920, 1080), false);   // default to fit so nothing is hidden
});

test('a tall phone screen showing a 9:16 feed hides under 20% and stays edge to edge', () => {
  assert.ok(cropFraction(390, 844, 1080, 1920) < 0.2);
  assert.equal(defaultFill(390, 844, 1080, 1920), true);
});

test('unknown sizes are treated as no crop', () => {
  assert.equal(cropFraction(0, 100, 1920, 1080), 0);
  assert.equal(cropFraction(100, 100, 0, 0), 0);
});
