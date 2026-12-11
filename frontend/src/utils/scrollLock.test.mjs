import test from 'node:test';
import assert from 'node:assert/strict';

import { acquireScrollLock, scrollLockCount } from './scrollLock.js';

const body = () => ({ style: { overflow: '' } });

test('overlays closing in any order always restore the original scroll', () => {
  const el = body();
  const a = acquireScrollLock(el);
  const b = acquireScrollLock(el);
  assert.equal(el.style.overflow, 'hidden');
  a(); // opened first, closed first: the old pattern restored the wrong value here
  assert.equal(el.style.overflow, 'hidden');
  b();
  assert.equal(el.style.overflow, '');
  assert.equal(scrollLockCount(), 0);
});

test('releasing twice is harmless', () => {
  const el = body();
  const a = acquireScrollLock(el);
  const b = acquireScrollLock(el);
  a(); a();
  assert.equal(el.style.overflow, 'hidden');
  b();
  assert.equal(el.style.overflow, '');
});

test('a pre-existing overflow value is restored', () => {
  const el = { style: { overflow: 'scroll' } };
  acquireScrollLock(el)();
  assert.equal(el.style.overflow, 'scroll');
});
