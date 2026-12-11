import test from 'node:test';
import assert from 'node:assert/strict';

import { boxToRect, clampToContainer, contentRect, normaliseBox } from './overlayGeometry.js';

const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-6, `${a} != ${b}`);

test('cover: wide image in portrait container is cropped left/right', () => {
  const r = contentRect(300, 400, 1600, 900, 'cover');
  close(r.h, 400);
  close(r.w, 400 * (1600 / 900));
  assert.ok(r.x < 0);
});

test('contain: wide image in portrait container is letterboxed top/bottom', () => {
  const r = contentRect(300, 400, 1600, 900, 'contain');
  close(r.w, 300);
  close(r.h, 300 * (900 / 1600));
  assert.ok(r.y > 0);
});

test('same aspect: content fills container exactly', () => {
  const r = contentRect(320, 180, 1920, 1080, 'cover');
  assert.deepEqual([r.x, r.y, r.w, r.h].map(Math.round), [0, 0, 320, 180]);
});

test('box maps through cover crop and stays aligned to the picture', () => {
  const rect = contentRect(300, 400, 1600, 900, 'cover');
  // A box covering the exact centre of the image must be centred in the container.
  const px = boxToRect({ x: 0.4, y: 0.4, width: 0.2, height: 0.2 }, rect);
  close(px.left + px.width / 2, 150);
  close(px.top + px.height / 2, 200);
});

test('mirrored preview flips x only', () => {
  const rect = { x: 0, y: 0, w: 100, h: 100 };
  const a = boxToRect({ x: 0.1, y: 0.2, width: 0.3, height: 0.3 }, rect, false);
  const b = boxToRect({ x: 0.1, y: 0.2, width: 0.3, height: 0.3 }, rect, true);
  close(a.left, 10);
  close(b.left, 60);
  close(a.top, b.top);
  close(a.width, b.width);
});

test('pixel boxes normalise against the original image size', () => {
  const n = normaliseBox({ bounding_box: { x: 480, y: 270, width: 960, height: 540 } }, 1920, 1080);
  assert.deepEqual(n, { x: 0.25, y: 0.25, width: 0.5, height: 0.5 });
  assert.equal(normaliseBox({ bounding_box: { x: 1, y: 1, width: 1, height: 1 } }, 0, 0), null);
});

test('boxes fully outside a cropped container are dropped, partial ones clamped', () => {
  assert.equal(clampToContainer({ left: -200, top: 10, width: 100, height: 50 }, 300, 400), null);
  const c = clampToContainer({ left: -20, top: 10, width: 100, height: 50 }, 300, 400);
  assert.deepEqual(c, { left: 0, top: 10, width: 80, height: 50 });
});
