import test from 'node:test';
import assert from 'node:assert/strict';

import { HEALTH_NOTE, authoritativeOilMl, displayWeight, fatView, formatPercent, formatScientific, formatWholeEstimate, healthConcern, healthObservation, healthRecommendation, healthState, marketView, oilView, totalOil, weightText } from './scanPresentation.js';
import { presentChicken } from '../pages/ai-scan/components/resultPresentation.js';

const scan938 = {
  display_oil_ml: 12.26, display_fat_g: 67.49, oil_method: 'allometric_regression', oil_source: 'ai',
  fat_oil: { status: 'OK', is_extrapolated: true, individual_yield_estimate_pct: 16.53, density_g_ml: 0.91,
    training_sample_count: 5, observed_research_range_kg: { min: 1.6, max: 2.5 } },
};

test('inconclusive screening is "unclear" even when the backend stored severity NONE / healthy true', () => {
  const s = healthState({ severity: 'NONE', healthy: true, health_screening: { status: 'INSUFFICIENT_VISUAL_EVIDENCE' } });
  assert.equal(s.label, 'Retake Photo');
  assert.equal(s.detail, "Take a clearer photograph showing the chicken's body and head.");
  assert.ok(!/healthy|no visible/i.test(s.label + s.detail));
});

test('exactly three health states', () => {
  assert.equal(healthState({ health_screening: { status: 'NO_VISIBLE_ABNORMALITIES' } }).label, 'Healthy');
  for (const status of ['POSSIBLE_VISIBLE_ABNORMALITIES', 'FURTHER_EXAMINATION_RECOMMENDED', 'URGENT_VET_ASSESSMENT']) {
    assert.equal(healthState({ health_screening: { status } }).label, 'Not Healthy');
  }
  assert.equal(healthState({}).label, 'Retake Photo');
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
import { estimateNote, marketCounts } from './scanPresentation.js';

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

test('one disclaimer names only what is estimated; measured values drop out; nothing estimated shows none', () => {
  const all = 'Weight, fat, oil, and market readiness are estimated from visual assessment.';
  const ready = { market_status: 'MARKET_LIKELY_READY', weight_method: 'legacy_visual' };
  assert.equal(estimateNote({ ...visual14, ...ready }), all);                                // experimental detail is no longer shown to farmers
  assert.equal(estimateNote({ ...chicken6, weight_source: 'ai', ...ready }), all);
  assert.equal(estimateNote([{ ...chicken6, ...ready }, { ...visual14, ...ready }]), all);   // said once for the list
  const scale = { ...chicken6, weight_source: 'scale', market_status: 'MARKET_READY_PRELIMINARY' };
  assert.equal(estimateNote(scale), 'Fat, oil, and market readiness are estimated from visual assessment.');   // weight is measured
  assert.equal(estimateNote({ display_weight: 1.9, weight_source: 'user', display_oil_ml: 30, oil_source: 'user', oil_method: null, market_status: 'MARKET_READY_PRELIMINARY' }),
    'Market readiness is estimated from visual assessment.');
  assert.equal(estimateNote({ display_weight: 1.9, weight_source: 'user', display_oil_ml: 30, oil_source: 'user', oil_method: null }), null);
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

// ---- market readiness: three farmer labels; backend status and thresholds untouched ------------------------------------------
const view = (c) => { const { key, label, estimated } = marketView(c); return { key, label, estimated }; };

test('every backend status maps to Market Ready / Not Market Ready / Needs Review', () => {
  assert.deepEqual(view({ market_status: 'MARKET_READY_PRELIMINARY', market_ready: true }), { key: 'ready', label: 'Market Ready', estimated: false });
  assert.deepEqual(view({ market_status: 'MARKET_LIKELY_READY', market_ready: true, weight_method: 'legacy_visual' }), { key: 'ready', label: 'Market Ready', estimated: true });
  assert.equal(view({ market_status: 'NOT_MARKET_READY' }).label, 'Not Market Ready');
  assert.equal(view({ market_status: 'NOT_MARKET_READY', weight_method: 'legacy_visual' }).label, 'Not Market Ready');   // no "(estimate)" suffix
  assert.equal(view({ market_status: 'PENDING_HEALTH_REVIEW' }).label, 'Not Market Ready');
  assert.equal(view({ market_status: 'URGENT_EXAMINATION_REQUIRED' }).label, 'Not Market Ready');
  for (const status of ['PENDING_ASSESSMENT', 'RESCAN_REQUIRED', 'NEEDS_CHECKING', 'SOMETHING_NEW']) assert.equal(view({ market_status: status }).label, 'Needs Review');
});

test('the old wording never reaches a farmer', () => {
  const bad = /unable to assess|only an estimate|no confirmed weight|unable to determine|likely ready|not yet ready|health check needed/i;
  for (const status of ['MARKET_READY_PRELIMINARY', 'MARKET_LIKELY_READY', 'NOT_MARKET_READY', 'PENDING_HEALTH_REVIEW', 'URGENT_EXAMINATION_REQUIRED', 'PENDING_ASSESSMENT', 'RESCAN_REQUIRED', 'NEEDS_CHECKING']) {
    const m = marketView({ market_status: status, weight_method: 'legacy_visual', display_weight: 1.5, market_target_kg: 1.5 });
    assert.doesNotMatch(`${m.label} ${m.hint ?? ''}`, bad, status);
  }
});

test('short, practical hints only where they help (Show More), never invented', () => {
  assert.equal(marketView({ market_status: 'MARKET_LIKELY_READY' }).hint, null);
  assert.equal(marketView({ market_status: 'NOT_MARKET_READY', display_weight: 1.2, market_target_kg: 1.5 }).hint, 'Below the 1.5 kg market weight.');
  assert.equal(marketView({ market_status: 'NOT_MARKET_READY' }).hint, null);
  assert.equal(marketView({ market_status: 'PENDING_HEALTH_REVIEW' }).hint, 'Health check recommended.');
  assert.match(marketView({ market_status: 'URGENT_EXAMINATION_REQUIRED' }).hint, /veterinarian/);
  assert.equal(marketView({ market_status: 'PENDING_ASSESSMENT', display_weight: null }).hint, 'Weight estimate unavailable.');
  assert.equal(marketView({ market_status: 'RESCAN_REQUIRED', display_weight: 1.6 }).hint, 'Take a clearer photo.');
});

test('scans saved before status codes existed read the same way', () => {
  assert.equal(marketView({ market_ready: true, market_ready_label: 'Market ready' }).key, 'ready');
  assert.equal(marketView({ market_ready_label: 'Ready for market' }).key, 'ready');
  assert.equal(marketView({ market_ready: true }).key, 'ready');
  assert.equal(marketView({ market_ready_label: 'Not ready' }).key, 'not_ready');
  assert.equal(marketView({ market_ready_label: 'Not yet ready (estimate)' }).key, 'not_ready');
  assert.equal(marketView({ market_ready_label: 'Likely ready (estimate)', market_ready: true }).key, 'ready');
  assert.equal(marketView({ market_ready_label: 'Needs weight measurement', market_ready: false }).key, 'review');
  assert.equal(marketView({}).key, 'review');
});

test('group counts always match the rows, estimated-ready included', () => {
  const rows = [
    { market_status: 'MARKET_LIKELY_READY' }, { market_status: 'MARKET_READY_PRELIMINARY' }, { market_status: 'NOT_MARKET_READY' },
    { market_status: 'PENDING_HEALTH_REVIEW' }, { market_status: 'PENDING_ASSESSMENT' },
  ];
  assert.deepEqual(marketCounts(rows), { ready: 2, not_ready: 2, review: 1, total: 5 });
  assert.equal(rows.filter((r) => marketView(r).key === 'ready').length, marketCounts(rows).ready);
  assert.deepEqual(marketCounts([]), { ready: 0, not_ready: 0, review: 0, total: 0 });
});

test('the figures themselves are identical before and after the wording change', () => {
  const c = presentChicken({ ...visual14, health_screening: null });
  assert.equal(weightText(c), '1.4');
  assert.equal(fatView(c).value, '133');
  assert.equal(oilView(c).value, '39');
  assert.equal(c.fat_oil.estimated_fat_g, 133.2);        // the saved scientific metadata is still on the record
  assert.equal(c.fat_oil.is_extrapolated, true);
});

// ---- health wording: Healthy / Not Healthy / Retake Photo, one disclaimer, plain Show More lines ---------------------------------
const HEALTHY = { health_screening: { status: 'NO_VISIBLE_ABNORMALITIES' } };
const WOUNDED = { health_screening: { status: 'POSSIBLE_VISIBLE_ABNORMALITIES', observations: [{ status: 'OBSERVED', label: 'Skin wounds or bleeding' }] } };
const BLURRY = { health_screening: { status: 'RESCAN_REQUIRED' } };

test('both unresolved statuses read "Retake Photo", never "Unclear", and never as Healthy', () => {
  for (const status of ['INSUFFICIENT_VISUAL_EVIDENCE', 'RESCAN_REQUIRED']) {
    const s = healthState({ healthy: true, severity: 'NONE', health_screening: { status } });
    assert.equal(s.label, 'Retake Photo');
    assert.doesNotMatch(s.label, /unclear|healthy/i);
  }
});

test('the one visual-screening disclaimer is the requested sentence and is not repeated per chicken', () => {
  assert.equal(HEALTH_NOTE, 'Health results are based on visible physical signs and are not a veterinary diagnosis.');
});

test('Show More: a healthy chicken has no concern text, a not-healthy one names the abnormality, a retake asks for a photo', () => {
  assert.equal(healthObservation(HEALTHY), 'No visible health concerns detected.');
  assert.equal(healthRecommendation(HEALTHY), null);
  assert.equal(healthObservation(WOUNDED), 'Skin wounds or bleeding');
  assert.equal(healthRecommendation(WOUNDED), 'Health check recommended.');
  assert.equal(healthRecommendation({ health_screening: { status: 'URGENT_VET_ASSESSMENT', observations: [] } }), 'See a veterinarian.');
  assert.equal(healthObservation({ health_screening: { status: 'FURTHER_EXAMINATION_RECOMMENDED', observations: [] } }), 'A visible health concern was detected.');
  assert.equal(healthObservation(BLURRY), null);
  assert.equal(healthRecommendation(BLURRY), "Take a clearer photograph showing the chicken's body and head.");
});

test('old scans keep their stored status: a saved "insufficient" result is NOT turned into Healthy', () => {
  assert.equal(healthState({ severity: 'NONE', healthy: true, health_screening: { status: 'INSUFFICIENT_VISUAL_EVIDENCE' } }).key, 'unclear');
  assert.equal(healthState({ healthy: true }).key, 'clear');                      // a pre-screening record that said healthy still says so
  assert.equal(healthState({ healthy: null }).key, 'unclear');
});
