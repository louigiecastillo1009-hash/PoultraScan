import assert from 'node:assert/strict';
import { test } from 'node:test';

import { createImageCache } from './protectedImageCache.js';

function setup(max = 2) {
  const loads = [];
  const revoked = [];
  const cache = createImageCache({
    max,
    load: async (key) => {
      loads.push(key);
      if (key.includes('bad')) throw new Error('404');
      return `blob:${key}`;
    },
    createUrl: (blob) => `url(${blob})`,
    revoke: (url) => revoked.push(url),
  });
  return { cache, loads, revoked };
}

test('the same photo is downloaded once however many places show it', async () => {
  const { cache, loads } = setup();
  const [a, b] = await Promise.all([cache.acquire('/p/1'), cache.acquire('/p/1')]);
  assert.equal(a, b);
  assert.deepEqual(loads, ['/p/1']);
});

test('an image that is on screen is never revoked, an unused one is dropped once over the limit', async () => {
  const { cache, revoked } = setup(2);
  await cache.acquire('/p/1');
  await cache.acquire('/p/2');
  await cache.acquire('/p/3');
  cache.release('/p/2'); // 3 entries > 2, only 2 is idle
  assert.deepEqual(revoked, ['url(blob:/p/2)']);
  assert.equal(cache.size(), 2);
  cache.release('/p/1');
  cache.release('/p/3');
  assert.equal(cache.size(), 2); // back under the limit, nothing else is revoked
});

test('the oldest unused image goes first', async () => {
  const { cache, revoked } = setup(1);
  await cache.acquire('/p/1');
  await cache.acquire('/p/2');
  cache.release('/p/1');
  assert.deepEqual(revoked, ['url(blob:/p/1)']);
});

test('a failed download is not cached, so the next attempt tries again', async () => {
  const { cache, loads } = setup();
  await assert.rejects(cache.acquire('/p/bad'));
  await assert.rejects(cache.acquire('/p/bad'));
  assert.equal(loads.filter((key) => key === '/p/bad').length, 2);
  assert.equal(cache.size(), 0);
});
