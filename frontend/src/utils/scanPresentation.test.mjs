import test from 'node:test';
import assert from 'node:assert/strict';

import { displayWeight, fatView, healthState, oilView, researchDetails } from './scanPresentation.js';
import { presentChicken } from '../pages/ai-scan/components/resultPresentation.js';

const scan938 = {
  display_oil_ml: 12.26, display_fat_g: 67.49, oil_method: 'allometric_regression', oil_source: 'ai',
  fat_oil: { status: 'OK', is_extrapolated: true, individual_yield_estimate_pct: 16.53, density_g_ml: 0.91,
    training_sample_count: 5, observed_research_range_kg: { min: 1.6, max: 2.5 } },
};

test('inconclusive screening is "unclear" even when the backend stored severity NONE / healthy true', () => {
  const s = healthState({ severity: 'NONE', healthy: true, health_screening: { status: 'INSUFFICIENT_VISUAL_EVIDENCE' } });
  assert.equal(s.label, 'Health assessment unclear');
  assert.equal(s.detail, 'Some areas of the chicken were not visible clearly.');
  assert.ok(!/healthy|no visible/i.test(s.label + s.detail));
});

test('exactly three health states', () => {
  assert.equal(healthState({ health_screening: { status: 'NO_VISIBLE_ABNORMALITIES' } }).label, 'No visible warning signs');
  for (const status of ['POSSIBLE_VISIBLE_ABNORMALITIES', 'FURTHER_EXAMINATION_RECOMMENDED', 'URGENT_VET_ASSESSMENT']) {
    assert.equal(healthState({ health_screening: { status } }).label, 'Possible health concern');
  }
  assert.equal(healthState({}).label, 'Health assessment unclear');
});

test('the experimental oil value is shown with its labels and one decimal', () => {
  const v = oilView(scan938);
  assert.equal(v.value, '12.3');
  assert.equal(v.badge, 'Experimental estimate');
  assert.equal(v.note, 'Estimated beyond the current research weight range.');
});

test('in-range research oil is a research estimate; unavailable shows one message; measured oil wins', () => {
  assert.equal(oilView({ display_oil_ml: 64.2, oil_method: 'research_regression' }).badge, 'Research estimate');
  const u = oilView({ display_oil_ml: null, oil_unavailable_message: 'Oil estimate unavailable for this weight range.' });
  assert.equal(u.kind, 'unavailable');
  assert.equal(oilView({ display_oil_ml: 50, oil_source: 'user' }).kind, 'measured');
});

test('fat is an estimate of collected fat, shown only for research methods and never when oil is user-measured', () => {
  assert.deepEqual(fatView(scan938), { value: '67.5', unit: 'g', badge: 'Research estimate' });
  assert.equal(fatView({ display_fat_g: 10, oil_method: 'assumption' }), null);
  assert.equal(fatView({ ...scan938, oil_source: 'user' }), null);
});

const chicken6 = {
  weight_source: 'scale', display_weight: 1.962, display_oil_ml: 62.65, display_fat_g: 168.69, oil_method: 'research_regression',
  fat_oil: { status: 'OK', raw_weight_kg: 1.962, processed_weight_kg: 1.9, display_weight_kg: 1.9,
    weight_processing_method: 'truncate_one_decimal', estimated_fat_g: 168.69, estimated_oil_g: 57.01,
    estimated_oil_ml: 62.65, estimated_oil_yield_pct: 33.8, density_g_ml: 0.91, is_extrapolated: false,
    model_status: 'experimental', oil_model_version: '0.1.0-experimental', training_sample_count: 5,
    observed_research_range_kg: { min: 1.6, max: 2.5 } },
};
const flat = (r) => r.sections.flatMap((s) => [...s.rows.map(([l, v]) => `${l}: ${v}`), s.formula, s.calculation].filter(Boolean));

test('the main card weight is the processed one-decimal weight; the raw reading stays in the details', () => {
  assert.equal(displayWeight(chicken6), 1.9);
  assert.equal(displayWeight({ display_weight: 1.962 }), 1.962);
  assert.ok(flat(researchDetails(chicken6)).includes('Original weight: 1.962 kg'));
});

test('research details lay out the researchers formulas dynamically from the backend values', () => {
  const lines = flat(researchDetails(chicken6));
  for (const expected of ['Weight used for calculation: 1.9 kg', 'Weight processing: Truncated to one decimal place',
    'Weight source: Scale reading', 'Estimated collected fat: 168.69 g', 'Estimated extracted oil: 57.01 g',
    'Estimated individual oil yield: 33.80%', 'Oil yield (%) = Extracted oil mass / Collected fat mass × 100',
    '57.01 / 168.69 × 100 = 33.80%', 'Oil density: 0.91 g/mL', 'Estimated oil volume: 62.65 mL',
    'Oil volume (mL) = Extracted oil mass / Oil density', '57.01 / 0.91 = 62.65 mL']) {
    assert.ok(lines.includes(expected), expected);
  }
});

test('two chickens produce independent details and are not hardcoded', () => {
  const other = { ...chicken6, fat_oil: { ...chicken6.fat_oil, estimated_oil_g: 10.15, estimated_fat_g: 63.97,
    estimated_oil_ml: 11.16, estimated_oil_yield_pct: 15.87, raw_weight_kg: 0.938, processed_weight_kg: 0.9, is_extrapolated: true } };
  const a = flat(researchDetails(chicken6)).join('|');
  const b = flat(researchDetails(other)).join('|');
  assert.notEqual(a, b);
  assert.ok(b.includes('10.15 / 63.97 × 100 = 15.87%'));
  assert.ok(researchDetails(other).notes.some((n) => n.includes('has not been independently validated')));
  assert.ok(!researchDetails(chicken6).notes.some((n) => n.includes('independently validated')));
});

test('details never mention an average yield and omit anything the backend did not supply', () => {
  const r = researchDetails(chicken6);
  assert.ok(!JSON.stringify(r).toLowerCase().includes('average oil'));
  const sparse = researchDetails({ fat_oil: { status: 'OK', estimated_oil_g: 5, estimated_oil_ml: 5.5, density_g_ml: 0.91 } });
  assert.ok(sparse.sections.every((s) => s.rows.every(([, v]) => v && !/undefined|null|NaN/.test(v))));
  assert.equal(researchDetails({ fat_oil: { status: 'OUT_OF_SUPPORTED_RANGE' } }), null);
});

test('presentChicken recognises the allometric method as a research estimate', () => {
  assert.equal(presentChicken({ oil_method: 'allometric_regression', estimated_oil_ml: 12.26 }).oil_is_research, true);
  assert.equal(presentChicken({ oil_method: 'assumption' }).oil_is_research, false);
});
