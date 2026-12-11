import test from 'node:test';
import assert from 'node:assert/strict';

import { createLatestRun } from './latestRun.js';

test('a newer photo makes every older run stale', () => {
  const run = createLatestRun();
  const first = run.start();
  assert.equal(first(), true);
  const second = run.start();
  assert.equal(first(), false);
  assert.equal(second(), true);
});

test('a slow answer for the first photo cannot overwrite the second', async () => {
  const run = createLatestRun();
  let shown = null;
  const choose = async (name, ms) => {
    const current = run.start();
    await new Promise((r) => setTimeout(r, ms));
    if (current()) shown = name;
  };
  await Promise.all([choose('first', 30), choose('second', 5)]);
  assert.equal(shown, 'second');
});
