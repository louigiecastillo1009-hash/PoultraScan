import test from 'node:test';
import assert from 'node:assert/strict';

import { authoritativeOilMl, displayWeight, fatView, formatPercent, formatScientific, formatWholeEstimate, healthConcern, healthState, marketView, oilView, totalOil, weightText } from './scanPresentation.js';
import { presentChicken } from '../pages/ai-scan/components/resultPresentation.js';

const scan938 = {
  display_oil_ml: 12.26, display_fat_g: 67.49, oil_method: 'allometric_regression', oil_source: 'ai',
  fat_oil: { status: 'OK', is_extrapolated: true, individual_yield_estimate_pct: 16.53, density_g_ml: 0.91,
    training_sample_count: 5, observed_research_range_kg: { min: 1.6, max: 2.5 } },
};

test('inconclusive screening is "unclear" even when the backend stored severity NONE / healthy true', () => {
  const s = healthState({ severity: 'NONE', healthy: true, health_screening: { status: 'INSUFFICIENT_VISUAL_EVIDENCE' } });
  assert.equal(s.label, 'Unclear');
  assert.equal(s.detail, 'Take a clearer photo.');
  assert.ok(!/healthy|no visible/i.test(s.label + s.detail));
});

test('exactly three health states', () => {
  assert.equal(healthState({ health_screening: { status: 'NO_VISIBLE_ABNORMALITIES' } }).label, 'Healthy');
  for (const status of ['POSSIBLE_VISIBLE_ABNORMALITIES', 'FURTHER_EXAMINATION_RECOMMENDED', 'URGENT_VET_ASSESSMENT']) {
    assert.equal(healthState({ health_screening: { status } }).label, 'Not Healthy');
  }
  assert.equal(healthState({}).label, 'Unclear');
});

test('the experimental oil value is a truncated whole number, flagged as experimental, with no explanatory text', () => {
  const v = oilView(scan938);
  assert.equal(v.value, '12');
  assert.equal(v.experimental, true);
  assert.equal(v.note, null);
});

test('in-range research oil is a research estimate; unavailable shows one message; measured oil wins', () => {
  assert.equal(oilView({ display_oil_ml: 64.2, oil_method: 'research_regression' }).experimental, false);
  const u = oilView({ display_oil_ml: null, oil_unavailable_message: 'Oil estimate unavailable for this weight range.' });
  assert.equal(u.kind, 'unavailable');
  assert.equal(oilView({ display_oil_ml: 50, oil_source: 'user' }).kind, 'measured');
});

test('fat is an estimate of collected fat, shown only for research methods and never when oil is user-measured', () => {
  assert.deepEqual(fatView(scan938), { value: '67', unit: 'g', experimental: true });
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

test('the main card weight is the processed one-decimal weight', () => {
  assert.equal(displayWeight(chicken6), 1.9);
  assert.equal(displayWeight({ display_weight: 1.962 }), 1.962);
});

test('presentChicken recognises the allometric method as a research estimate', () => {
  assert.equal(presentChicken({ oil_method: 'allometric_regression', estimated_oil_ml: 12.26 }).oil_is_research, true);
  assert.equal(presentChicken({ oil_method: 'assumption' }).oil_is_research, false);
});

test('values are formatted once from the full-precision backend value (no double rounding)', () => {
  const c = { display_oil_ml: 62.65, display_fat_g: 168.7, oil_method: 'research_regression',
    fat_oil: { status: 'OK', estimated_oil_ml: 62.647632741, estimated_fat_g: 168.691588785, estimated_oil_g: 57.009345794, estimated_oil_yield_pct: 33.795013850, density_g_ml: 0.91 } };
  assert.equal(oilView(c).value, '62');
  assert.equal(fatView(c).value, '168');
});

test('truncation, not rounding: the primary fat and oil values (task table)', () => {
  const cases = [[168.69, '168'], [168.99, '168'], [162.0, '162'], [62.65, '62'], [62.99, '62'], [11.16, '11'], [171.9, '171'],
    [192.21, '192'], [63.97, '63'], [303.61, '303'], [78.38, '78'], [0, '0'], [0.4, '<1'], [0.99, '<1'], [1, '1'], ['62.65', '62']];
  for (const [input, expected] of cases) assert.equal(formatWholeEstimate(input), expected, String(input));
});

test('unavailable and invalid values are never shown as zero', () => {
  for (const bad of [null, undefined, '', '   ', NaN, Infinity, -Infinity, -1, -0.5, 'abc', true, {}]) {
    assert.equal(formatWholeEstimate(bad), null, String(bad));
  }
  assert.equal(oilView({ display_oil_ml: -3, oil_method: 'research_regression' }).kind, 'unavailable');
  assert.equal(fatView({ display_fat_g: NaN, oil_method: 'research_regression' }), null);
});

test('scientific, percentage and weight formatting', () => {
  assert.equal(formatScientific(57.009345794), '57.01');
  assert.equal(formatScientific(null), null);
  assert.equal(formatPercent(33.795013850), '33.80%');
  assert.equal(formatPercent(undefined), null);
  assert.equal(weightText({ fat_oil: { processed_weight_kg: 3 }, display_weight: 3 }), '3.0');
  assert.equal(weightText({ fat_oil: { processed_weight_kg: 1.9 }, display_weight: 1.962 }), '1.9');
  assert.equal(weightText({ display_weight: 1.75 }), '1.75');          // no backend weight record: shown as received, never re-truncated here
});

test('formatting never mutates or feeds back into the source data', () => {
  const c = Object.freeze({ display_oil_ml: 62.65, oil_method: 'research_regression',
    fat_oil: Object.freeze({ status: 'OK', estimated_oil_ml: 62.647632741, estimated_fat_g: 168.691588785, estimated_oil_g: 57.009345794, estimated_oil_yield_pct: 33.79501385, density_g_ml: 0.91 }) });
  oilView(c); fatView(c); oilView(c);
  assert.equal(c.fat_oil.estimated_oil_ml, 62.647632741);
  assert.equal(authoritativeOilMl(c), 62.647632741);
});

test('totals sum the authoritative values and are truncated once (not the sum of truncated values)', () => {
  const mk = (ml) => ({ display_oil_ml: Math.round(ml * 100) / 100, oil_method: 'research_regression', fat_oil: { status: 'OK', estimated_oil_ml: ml } });
  const chickens = [mk(62.647), mk(78.381), mk(11.158)];
  assert.ok(Math.abs(totalOil(chickens) - 152.186) < 1e-9);
  assert.equal(formatWholeEstimate(totalOil(chickens)), '152');            // 62 + 78 + 11 would have been 151
  assert.equal(totalOil([]), null);
});

test('zero is a real value and is not treated as missing', () => {
  assert.equal(oilView({ display_oil_ml: 0, oil_method: 'research_regression' }).kind, 'research');
  assert.equal(oilView({ display_oil_ml: 0, oil_method: 'research_regression' }).value, '0');
});

test('a Not Healthy chicken shows a short description built only from observed findings', () => {
  const concern = {
    health_screening: {
      status: 'POSSIBLE_VISIBLE_ABNORMALITIES',
      observations: [
        { status: 'OBSERVED', label: 'Possible leg injury' },
        { status: 'UNCERTAIN', label: 'Swollen eye' },
        { status: 'OBSERVED', label: 'Possible leg injury' },
      ],
    },
  };
  assert.equal(healthConcern(concern), 'Possible leg injury');
  assert.equal(healthConcern({ health_screening: { status: 'POSSIBLE_VISIBLE_ABNORMALITIES', observations: [] } }), null);
  assert.equal(healthConcern({ health_screening: { status: 'NO_VISIBLE_ABNORMALITIES' } }), null);
  assert.match(
    healthConcern({ health_screening: { status: 'URGENT_VET_ASSESSMENT', observations: [{ status: 'OBSERVED', label: 'Visible wound' }] } }),
    /Visible wound\. See a veterinarian/
  );
});

// ---- a visual 1.4 kg weight: experimental extrapolation, disclosed -------------------------------------------------
import { APPROXIMATE, APPROXIMATE_EXPERIMENTAL, estimateNote } from './scanPresentation.js';

const visual14 = {
  weight_source: 'ai', weight_method: 'ai_visual', display_weight: 1.4, display_oil_ml: 39.4, display_fat_g: 133.2,
  oil_method: 'allometric_regression',
  fat_oil: { status: 'OK', raw_weight_kg: 1.4, processed_weight_kg: 1.4, display_weight_kg: 1.4, estimated_fat_g: 133.2,
    estimated_oil_g: 35.9, estimated_oil_ml: 39.4, is_extrapolated: true, model_status: 'experimental' },
};

test('a visual 1.4 kg weight shows weight, fat and oil, with fat and oil flagged experimental', () => {
  assert.equal(weightText(visual14), '1.4');
  assert.equal(fatView(visual14).experimental, true);
  assert.equal(oilView(visual14).kind, 'experimental');
  assert.equal(oilView(visual14).experimental, true);
});

test('one qualification: experimental fat/oil say so, in-range estimates are plain approximations, measured values need none', () => {
  assert.equal(estimateNote(visual14), APPROXIMATE_EXPERIMENTAL);
  assert.equal(estimateNote(visual14), 'Approximate values. Fat and oil estimates are experimental.');
  assert.equal(estimateNote({ ...chicken6, weight_source: 'ai' }), APPROXIMATE);          // validated range: not labelled experimental
  assert.equal(APPROXIMATE, 'Approximate values.');
  assert.equal(estimateNote({ display_weight: 1.9, weight_source: 'user', display_oil_ml: 30, oil_source: 'user', oil_method: null }), null);
  assert.equal(estimateNote([chicken6, visual14]), APPROXIMATE_EXPERIMENTAL);              // any experimental chicken: said once for the list
  assert.equal(estimateNote([]), null);
});

test('in-range scale weights keep fat as a non-experimental estimate', () => {
  assert.equal(fatView(chicken6).experimental, false);
});

test('a chicken without a weight never gets numbers or a fake zero', () => {
  const none = { display_weight: null, display_oil_ml: null, oil_method: null, fat_oil: null };
  assert.equal(fatView(none), null);
  assert.equal(oilView(none).kind, 'unavailable');
  assert.equal(estimateNote(none), null);
});

// ---- market readiness: plain status, optional one-phrase reason; backend status and thresholds untouched ----------------------
test('market readiness reads Ready / Not yet ready / Unable to assess, with a short reason only when it helps', () => {
  assert.deepEqual(marketView({ market_status: 'MARKET_READY_PRELIMINARY', market_ready: true }), { key: 'ready', label: 'Ready', reason: null });
  assert.deepEqual(marketView({ market_status: 'NOT_MARKET_READY', display_weight: 1.2, market_target_kg: 1.5 }),
    { key: 'not_ready', label: 'Not yet ready', reason: 'Below target weight.' });
  assert.equal(marketView({ market_status: 'NOT_MARKET_READY' }).reason, null);                      // no invented reason
  assert.equal(marketView({ market_status: 'PENDING_ASSESSMENT', display_weight: null }).label, 'Unable to assess');
  assert.equal(marketView({ market_status: 'PENDING_ASSESSMENT', display_weight: null }).reason, 'No weight available.');
  assert.equal(marketView({ market_status: 'RESCAN_REQUIRED' }).reason, 'Retake the photo.');
  assert.equal(marketView({ market_status: 'NEEDS_CHECKING', display_weight: 1.5 }).reason, 'Weight is only an estimate.');   // AI visual weight at/over target
  assert.equal(marketView({ market_status: 'NEEDS_CHECKING', display_weight: 1.5 }).label, 'Unable to assess');
  // Approved estimated classification (AI weight, no manual input): explicit "(estimate)" wording, never a plain "Ready".
  assert.deepEqual(marketView({ market_status: 'MARKET_LIKELY_READY', market_ready: true, weight_method: 'legacy_visual' }),
    { key: 'likely', label: 'Likely ready (estimate)', reason: null });
  assert.equal(marketView({ market_status: 'NOT_MARKET_READY', weight_method: 'legacy_visual', display_weight: 1.4, market_target_kg: 1.5 }).label,
    'Not yet ready (estimate)');
  assert.equal(marketView({ market_status: 'NOT_MARKET_READY', weight_method: 'scale_reading', display_weight: 1.4, market_target_kg: 1.5 }).label,
    'Not yet ready');                                                                                        // measured: no suffix
  assert.deepEqual(marketView({ market_status: 'PENDING_HEALTH_REVIEW' }), { key: 'health', label: 'Health check needed', reason: null });
  assert.equal(marketView({ market_status: 'MARKET_READY_PRELIMINARY', market_ready: true, weight_method: 'scale_reading' }).label, 'Ready');
  const urgent = marketView({ market_status: 'URGENT_EXAMINATION_REQUIRED' });                          // a health concern is never softened
  assert.equal(urgent.key, 'urgent');
  assert.equal(marketView({ market_ready: true, market_ready_label: 'Market ready' }).key, 'ready'); // scans saved before statuses existed
  assert.equal(marketView({ market_ready_label: 'Not ready' }).label, 'Not yet ready');
});

test('the figures themselves are identical before and after the wording change', () => {
  const c = presentChicken({ ...visual14, health_screening: null });
  assert.equal(weightText(c), '1.4');
  assert.equal(fatView(c).value, '133');
  assert.equal(oilView(c).value, '39');
  assert.equal(c.fat_oil.estimated_fat_g, 133.2);        // the saved scientific metadata is still on the record
  assert.equal(c.fat_oil.is_extrapolated, true);
});
