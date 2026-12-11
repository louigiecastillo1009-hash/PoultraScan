import test from 'node:test';
import assert from 'node:assert/strict';

import {
  canStart, confirmSame, currentStep, enhancedAllowed, initialState, retake, setPhoto, sourceOf,
} from './enhancedSteps.js';

const file = (name) => ({ name });

test('steps follow the missing photo: side, then top, then review', () => {
  let s = initialState();
  assert.equal(currentStep(s), 'side');
  s = setPhoto(s, 'side', file('a.jpg'));
  assert.equal(currentStep(s), 'top');
  s = setPhoto(s, 'top', file('b.jpg'));
  assert.equal(currentStep(s), 'review');
});

test('a scan cannot start until both photos exist and the person confirms one chicken', () => {
  let s = setPhoto(setPhoto(initialState(), 'side', file('a')), 'top', file('b'));
  assert.equal(canStart(s), false);
  s = confirmSame(s, true);
  assert.equal(canStart(s), true);
  assert.equal(canStart(confirmSame(initialState(), true)), false);     // nothing to confirm yet
});

test('retaking or replacing a photo withdraws the same-chicken confirmation', () => {
  let s = confirmSame(setPhoto(setPhoto(initialState(), 'side', file('a')), 'top', file('b')), true);
  assert.equal(canStart(retake(s, 'top')), false);
  assert.equal(retake(s, 'top').side.name, 'a');                        // the other photo is kept
  assert.equal(setPhoto(s, 'side', file('c')).sameChicken, false);       // replacing = must confirm again
  assert.equal(currentStep(retake(s, 'side')), 'side');
});

test('invalid input leaves the state unchanged', () => {
  const s = initialState();
  assert.equal(setPhoto(s, 'front', file('a')), s);
  assert.equal(setPhoto(s, 'side', null), s);
  assert.equal(retake(s, 'nope'), s);
});

test('enhanced scan is offered for single chicken scans only', () => {
  assert.equal(enhancedAllowed('single'), true);
  assert.equal(enhancedAllowed('multiple'), false);
});

test('camera photos are labelled as camera captures, uploads otherwise', () => {
  assert.equal(sourceOf([file('capture-1.jpg'), file('x.jpg')]), 'WEBCAM');
  assert.equal(sourceOf([file('x.jpg'), file('y.png')]), 'UPLOAD');
});
