import test from 'node:test';
import assert from 'node:assert/strict';

import { AFTER_VERIFY_PATH, outcomeFromError, outcomeFromResponse } from './verifyOutcome.js';

test('a verified response with a session means signed in', () => {
  assert.equal(outcomeFromResponse({ verified: true, session: true }), 'signedIn');
});

test('verified without a session never shows as signed in', () => {
  assert.equal(outcomeFromResponse({ verified: true, session: false, reason: 'SESSION_FAILED' }), 'verifiedNoSession');
  assert.equal(outcomeFromResponse({ verified: true, session: false, reason: 'OTHER_ACCOUNT_SIGNED_IN' }), 'otherAccount');
  assert.equal(outcomeFromResponse({ session: true }), 'invalid');   // session without verification is not trusted
  assert.equal(outcomeFromResponse(null), 'invalid');
});

test('error codes map to their own pages', () => {
  assert.equal(outcomeFromError({ status: 400, code: 'expired' }), 'expired');
  assert.equal(outcomeFromError({ status: 400, code: 'used' }), 'used');
  assert.equal(outcomeFromError({ status: 400, code: 'invalid' }), 'invalid');
  assert.equal(outcomeFromError({ status: 400 }), 'invalid');
});

test('network, timeout, server and rate-limit failures can be retried', () => {
  assert.equal(outcomeFromError({ kind: 'network', status: 0 }), 'retry');
  assert.equal(outcomeFromError({ kind: 'timeout' }), 'retry');
  assert.equal(outcomeFromError({ status: 429 }), 'retry');
  assert.equal(outcomeFromError(new Error('offline')), 'retry');
});

test('the destination is fixed, not taken from the URL', () => {
  assert.equal(AFTER_VERIFY_PATH, '/dashboard');
});
