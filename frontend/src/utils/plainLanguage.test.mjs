import test from 'node:test';
import assert from 'node:assert/strict';

import { HEALTH, healthText, marketLabel, plainError } from './plainLanguage.js';

test('every screening status has a label and a one-line summary', () => {
  for (const [code, text] of Object.entries(HEALTH)) {
    assert.ok(text.label.length > 3 && text.summary.length > 10, code);
  }
});

test('health wording comes from the stable code, not the stored (possibly old) label', () => {
  const old = { status: 'NO_VISIBLE_ABNORMALITIES', status_label: 'No visible abnormalities in assessed regions' };
  assert.equal(healthText(old).label, 'No visible health issues detected');
  assert.equal(healthText({ status: 'SOMETHING_NEW', status_label: 'Kept' }).label, 'Kept');
  assert.equal(healthText(null).label, 'Health check unavailable');
});

test('the clean-photo summary never claims the chicken is healthy', () => {
  assert.match(HEALTH.NO_VISIBLE_ABNORMALITIES.summary, /cannot confirm/);
});

test('market labels map legacy stored text and codes to the same words', () => {
  assert.equal(marketLabel({ market_ready_label: 'Check weight' }), 'Needs weight measurement');
  assert.equal(marketLabel({ market_ready_label: 'Market ready' }), 'Ready for market');
  assert.equal(marketLabel({ market_status: 'PENDING_HEALTH_REVIEW' }), 'Needs health check');
  assert.equal(marketLabel({ market_ready: true }), 'Ready for market');
  assert.equal(marketLabel({ market_ready: false }), 'Needs weight measurement');
});

test('errors: friendly server errors pass through, technical text is replaced', () => {
  assert.equal(plainError(Object.assign(new Error('The scan is taking too long. Please try again.'), { kind: 'timeout' })),
    'The scan is taking too long. Please try again.');
  assert.equal(plainError(new Error('Gemini counting failed: 401 api_key invalid')), 'Something went wrong. Please try again.');
  assert.equal(plainError(new Error('Please upload a clear photo of a chicken.')), 'Please upload a clear photo of a chicken.');
  assert.equal(plainError(Object.assign(new Error('image: field required'), { status: 422 })), 'Please check the details and try again.');
  assert.equal(plainError(Object.assign(new Error(''), { status: 429 })), 'The scanner is busy. Please try again in a moment.');
  assert.equal(plainError(null, 'Fallback.'), 'Fallback.');
});

test('a failure is not described as an internet problem unless it was one', () => {
  const server = plainError(Object.assign(new Error('Something went wrong on our side. Please try again.'), { kind: 'server' }));
  assert.ok(!/internet|connection/i.test(server));
});
