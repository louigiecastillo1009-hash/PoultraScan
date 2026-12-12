import test from 'node:test';
import assert from 'node:assert/strict';

import { laplacianVariance, exposureStats, motionBetween, pickBestFrame, captureBestFrame } from './frameQuality.js';

const W = 32;
const H = 32;
const flat = (v) => new Uint8ClampedArray(W * H).fill(v);
const checker = (lo, hi, cell) => {
  const g = new Uint8ClampedArray(W * H);
  for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) g[y * W + x] = ((Math.floor(x / cell) + Math.floor(y / cell)) % 2 ? hi : lo);
  return g;
};
const imageData = (gray) => {
  const data = new Uint8ClampedArray(W * H * 4);
  gray.forEach((v, i) => { data[i * 4] = v; data[i * 4 + 1] = v; data[i * 4 + 2] = v; data[i * 4 + 3] = 255; });
  return { data, width: W, height: H };
};

test('a flat frame has zero Laplacian variance; sharp edges score higher than soft ones', () => {
  assert.equal(laplacianVariance(flat(120), W, H), 0);
  assert.ok(laplacianVariance(checker(60, 180, 1), W, H) > laplacianVariance(checker(110, 130, 1), W, H));
});

test('exposure stats report clipping', () => {
  assert.ok(exposureStats(flat(0)).clippedFraction === 1);
  assert.ok(Math.abs(exposureStats(flat(100)).mean - 100) < 1e-9);
});

test('motion is null without a comparable previous frame', () => {
  assert.equal(motionBetween(null, flat(1)), null);
  assert.equal(motionBetween(flat(10), flat(30)), 20);
});

test('picks the sharpest steady frame and rejects black frames', () => {
  const m = [
    { sharpness: 40, brightness: 120, clippedFraction: 0, motion: null },
    { sharpness: 300, brightness: 120, clippedFraction: 0, motion: 3 },
    { sharpness: 900, brightness: 4, clippedFraction: 0.9, motion: 2 },
  ];
  assert.equal(pickBestFrame(m).index, 1);
  assert.equal(pickBestFrame([]).index, -1);
  assert.equal(pickBestFrame([m[2]]).index, -1);
});

test('captureBestFrame keeps only the best frame and encodes just the improving ones', async () => {
  const sequence = [checker(110, 130, 1), checker(60, 180, 1), checker(100, 140, 1)];
  let call = 0;
  let encoded = 0;
  const out = await captureBestFrame({
    grab: () => imageData(sequence[call++]),
    encode: async () => { encoded += 1; return `blob-${call - 1}`; },
    frames: 3,
    intervalMs: 0,
  });
  assert.equal(out.chosen, 1);
  assert.equal(out.blob, 'blob-1');
  assert.ok(encoded <= 2); // frame 2 never beat frame 1, so it was never encoded
});
