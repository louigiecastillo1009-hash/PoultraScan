# Assessment completeness: audit, root causes, fixes and evaluation

Date: 2026-12-16. Nothing committed, pushed or deployed. No AI provider was called (quota untouched); the vision call is stubbed in every test. Regression coefficients were not modified.
Machine-readable: `docs/assessment/completeness_benchmark.json` (synthetic, see section 12). Scale and perspective questions are in `SCALE_AWARE_WEIGHT_ESTIMATION.md`.

## 1. Existing architecture (what actually runs)

The lifecycle, as found in the repository (file: role):

| Stage | Implementation | Notes |
|---|---|---|
| Capture, detection, verification | `scan_cv/detector.py`, `scan_cv/object_validation.py`, `DetectionService._require_verified` | Only verified chickens are persisted. Unchanged. |
| Segmentation, geometry, depth | `scan_cv/enrich.py` (one depth map per photo, one mask per chicken) | Depth is **off by default** (`DEPTH_ESTIMATION_ENABLED=false` in `.env` and `.env.example`). |
| Weight source | `services/weight_selection.py` (typed > verified scale > approved calibrated regression > visual AI estimate > nothing) | Strict priority, never averaged. Unchanged. |
| Visual weight | `ai` observation batch (`observe_chickens`), one request for all crops; one **selective** retry for a missing answer (`services/individual_assessment.retry_missing_observations`, at most 6 crops, only when the model weighed other birds) | Provider fallback and circuit breaker live in `ai/orchestrator.py` and `ai/resilience.py`. |
| Eligibility | `individual_assessment.assess_verified_chicken` + `weight_evidence.assess` | Visual weight is withheld only for a recoverable capture problem (too close/far, cut off, blocked, blurry, dark). Missing marker, depth or landmarks never block it. |
| Fat, oil | `services/oil_estimator.estimate_oil` -> `services/fat_oil_engine.estimate_fat_oil` | Local arithmetic. No provider, network or model framework. |
| Persistence | `AIPredictionService._finalize_single_chicken`, one savepoint per chicken (`finalize_isolated`) | A chicken whose persistence fails is reported as `ASSESSMENT_ERROR` and the others are kept. |
| Display | `frontend/src/pages/ai-scan/components` (`chickenFigures.js`, `ChickenDetails.jsx`, `TotalsFooter.jsx`) | Totals already show "N of M chickens". |

## 2. Root causes of the incomplete results

I could not reproduce from the original failed photograph: it is not in the repository (`docs/V2_FINAL_STRATEGY.md`). The causes below are established from code and from reproducing the reported numbers with the real engine.

**Fat and oil missing while weight exists.** The reported scan was 1.6 kg: fat 133 g, oil 39 mL; 1.5 kg and 1.4 kg: none. The real engine gives 1.6 kg: **133.4 g fat, 39.0 mL oil** (matches to the reported rounding) and, with extrapolation off, **1.5 kg and 1.4 kg are withheld as `OUT_OF_SUPPORTED_RANGE`** because the fitted research range is 1.6-2.5 kg. This is the sole cause that fits the pattern. It was not an omitted local calculation, a provider failure or a frontend mapping error: fat and oil are computed locally in `_finalize_single_chicken` for every chicken that has a weight. The experimental allometric pathway (0.8-3.4 kg) existed but was off; `ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION` defaults to **true** in the code since 2026-12-15 (`.env.example` also `true`; `.env` does not override it). With it on, 1.4 and 1.5 kg now get fat and oil (113.3 g / 30.4 mL and 123.9 g / 35.6 mL, labelled experimental and extrapolated).

**Weight missing** (not reproducible from the lost photo; these are the code paths that produce it):
1. The vision answer carries no weight for that chicken (`VISION_NO_WEIGHT_RETURNED`), or the provider returned nothing for it. A selective retry exists, but only when the model weighed *other* birds (otherwise the model is refusing and a retry doubles cost).
2. Provider outage or quota (`VISION_PROVIDER_UNAVAILABLE`); the provider circuit breaker prevents repeat calls to an exhausted provider.
3. Framing/measurement-readiness status (`TOO_FAR`, `PARTLY_VISIBLE`, `OBSTRUCTED`...), or the quality tier `insufficient`, withholding the unvalidated visual estimate.
4. `SCAN_ALLOW_LEGACY_VISUAL_WEIGHT=false` (visual weight disabled).

Each has a specific reason code in `services/assessment_trace.py` and a farmer-facing message. None of these is silently converted into "available".

## 3. What was changed (all additive; no value is created or altered)

| File | Change |
|---|---|
| `services/assessment_completeness.py` (new) | The one validator: per-chicken state (`complete`, `recover_locally`, `needs_clearer_view`, `blocked_unsupported`, `provider_unavailable`, `partial`), scan coverage (weight, fat, oil, health, complete measurements, complete assessments), and idempotent `recover_missing_fat_oil(db, scan_id)`. |
| `services/perspective_evidence.py` (new) | Diagnostic only, see the other document. |
| `services/ai_prediction_service.py` | Each chicken result carries `assessment_completeness`; the scan aggregate carries `assessment_coverage` and `perspective`; chickens in an ambiguous pair carry `perspective_note`. Weights, fat, oil, sources, and persistence are untouched. |
| `frontend/.../ChickenDetails.jsx` | In Show More: an "Assessment" row with the specific action when a chicken is incomplete; a "Camera view" note when perspective is ambiguous. |
| Tests | `tests/test_assessment_completeness.py` (49 tests). |
| Tools | `scripts/benchmark_completeness.py`. |

Not changed: detector, regression coefficients, weight priority, provider list, quota logic, database schema, the existing scan-history format.

## 4. Research-range and experimental regression (verified against the repository)

| Model | Fat (g) | Oil (g) | Fitted on |
|---|---|---|---|
| Linear, 1.6-2.5 kg | 117.57009346 W - 54.69158879 | 71.58878505 W - 79.00934579 | 5 researcher chickens |
| Allometric, 0.8-3.4 kg, experimental | 73.31501682 W^1.29344294 | 12.89867792 W^2.27147535 | the same 5 chickens (extrapolated) |

Oil volume (mL) = oil (g) / 0.91; individual yield = oil / fat x 100. These match the brief's documented values and `models/{fat,oil}/*.json`; a test asserts them. Both are fitted to five records, so neither is independently validated, and the allometric form is an extrapolation outside 1.6-2.5 kg. The app never uses a fixed average yield.

**Precision policy (existing, unchanged):** the raw weight is preserved internally and returned as `raw_weight_kg`; the regression runs on the weight truncated to one decimal (`truncate_one_decimal`). Impact: a weight truncated by up to 0.099 kg shifts linear fat by up to about 11.7 g and oil by up to about 7.2 g. This is the authorised behaviour; it is documented here, not altered. Display formatting is separate from the calculation.

### Boundary results (real engine; processed weight shown)

| Input kg | Processed | Model | Fat g | Oil g | Oil mL | Yield % |
|---|---|---|---|---|---|---|
| 0.7 | 0.7 | withheld (below 0.8) | none | none | none | none |
| 0.8 | 0.8 | allometric | 54.9 | 7.8 | 8.5 | 14.1 |
| 0.9 | 0.9 | allometric | 64.0 | 10.2 | 11.2 | 15.9 |
| 1.0 | 1.0 | allometric | 73.3 | 12.9 | 14.2 | 17.6 |
| 1.2 | 1.2 | allometric | 92.8 | 19.5 | 21.4 | 21.0 |
| 1.4 | 1.4 | allometric | 113.3 | 27.7 | 30.4 | 24.4 |
| 1.5 | 1.5 | allometric | 123.9 | 32.4 | 35.6 | 26.2 |
| 1.59 | 1.5 | allometric | 123.9 | 32.4 | 35.6 | 26.2 |
| 1.6 | 1.6 | linear | 133.4 | 35.5 | 39.0 | 26.6 |
| 1.9 | 1.9 | linear | 168.7 | 57.0 | 62.6 | 33.8 |
| 2.0 | 2.0 | linear | 180.4 | 64.2 | 70.5 | 35.6 |
| 2.1 | 2.1 | linear | 192.2 | 71.3 | 78.4 | 37.1 |
| 2.49 | 2.4 | linear | 227.5 | 92.8 | 102.0 | 40.8 |
| 2.5 | 2.5 | linear | 239.2 | 100.0 | 109.8 | 41.8 |
| 2.51 | 2.5 | linear | 239.2 | 100.0 | 109.8 | 41.8 |
| 2.8 | 2.8 | allometric | 277.7 | 133.7 | 147.0 | 48.2 |
| 3.0 | 3.0 | allometric | 303.6 | 156.4 | 171.9 | 51.5 |
| 3.4 | 3.4 | allometric | 357.0 | 207.9 | 228.4 | 58.2 |
| 3.5 / 3.9 / 4.0 | 3.5 / 3.9 / 4.0 | withheld (above 3.4) | none | none | none | none |

Discontinuities, reported and not smoothed: at 1.6 kg the two models differ by 1.2 g fat and 2.0 g oil (allometric 134.7 / 37.5 vs linear 133.4 / 35.5); at 2.5 kg by 0.6 g fat and 3.4 g oil (239.8 / 103.4 vs 239.2 / 100.0). The step between 1.5 kg (allometric) and 1.6 kg (linear) is +9.5 g fat and +3.1 g oil, which is mostly the 0.1 kg of real slope, not the model switch. The derived yield rises from 14% at 0.8 kg to 58% at 3.4 kg; that steep rise is a property of fitting two curves to five birds and is one more reason these are experimental. Physical-validity gates (non-negative, oil <= fat <= body mass, yield 0-100%, finite) run on both forms; failures are withheld with `OIL_INCONSISTENT`, never clamped. All 17 boundary weights passed them.

## 5. Local regression independence

Tests assert, with sockets blocked and every provider key removed, that fat and oil are computed for 1.4, 1.9, 2.4 and 3.0 kg; and that opening every provider's circuit breaker leaves the regression unaffected. No code path from `estimate_fat_oil` reaches `ai/`.

## 6. Completeness validator and recovery

- A scan is "all complete" only when every verified chicken (including those that failed finalisation) has weight, fat, oil and a health result. Missing values are never counted as zero; an unavailable provider is never a Healthy result.
- `recover_locally`: weight present, fat/oil missing, regression applies. `blocked_unsupported`: weight outside every range, kept with its reason. `needs_clearer_view` / `provider_unavailable`: weight absent, with the matching action text.
- `recover_missing_fat_oil(db, scan_id)` updates the existing prediction row only: no new chicken, prediction or scan; no provider; no weight change; never overwrites a stored fat/oil; idempotent (second run examines nothing). Tested on a saved scan whose fat/oil were wiped.
- It is **not scheduled or called automatically** anywhere: wiring it into scan-history reads or a job is a product decision (it writes to history). Today the history read path already derives missing fat/oil from the stored weight (`_effective_values`), so users see them without it.

Weight recovery beyond the existing mechanisms was **not** added: the retry-once and provider fallback already exist; a second capture of the same chicken, a re-run on a clearer buffered frame, or a new local weight estimator would need new evidence or an unvalidated model, which the brief forbids.

## 7. Group reliability (tested through the real service on an in-memory database)

- Six chickens, weights 1.0, 1.4, 1.9, 2.0, 2.5, 3.0 kg: six distinct chicken ids, each with fat and oil computed from its *own* weight, all `complete`, coverage 100%.
- One chicken's answer missing (and its retry failing): four rows kept, the gap stays empty (no average, no default), the other three complete, scan not reported complete, weight coverage 3 of 4.
- A weight of 3.8 kg: kept; fat and oil withheld; state `blocked_unsupported`; the neighbour is unaffected.

## 8. Before / after (software only)

| Metric | Before | After | Basis |
|---|---|---|---|
| Fat / oil / complete-measurement coverage, weights 0.7-3.6 kg grid, any group size 1-6 | 33.3% | 90.0% | **Synthetic grid** (27 of 30 weights supported). Not field coverage; it depends entirely on the grid. |
| Fat/oil coverage inside 1.6-2.5 kg | 100% | 100% | Synthetic |
| Fat/oil coverage 0.8-1.59 and 2.51-3.4 kg | 0% | 100% | Synthetic |
| Outside 0.8-3.4 kg | 0% | 0% | Synthetic, deliberate: no invention |
| Weight-only assessments | 66.7% of grid chickens | 10.0% | Synthetic (only unsupported weights remain) |
| Weight coverage | not measured | not measured | needs the live benchmark (uses provider quota; not run) |
| Incorrect chicken associations | not measured in the field | 0 in all six-chicken tests | Tests |
| AI requests per scan | unchanged | unchanged | No new request anywhere; fat/oil are local |
| Added latency | n/a | about 0.03 ms to classify six chickens (measured, 1,000 repetitions) | End-to-end assessment latency was not measured (it is dominated by the provider call, which was stubbed) |
| Automatic recovery success | not measured | not measured | needs real failures |
| Accuracy | not measured | not measured | needs scale-weighed chickens |

"Before" is the same engine with the extrapolation flag off, which is the state that produced the reported scan.

## 9. Group totals, UI, persistence

Totals already show "N of M chickens" and never count a missing value as zero. The new Assessment row replaces generic "Not available" style text for incomplete chickens with the specific action. The existing generic fallback "Shown once a weight is available." in the oil row was left in place for chickens without an assessment object (older saved scans). Placeholders were audited in `chickenFigures.js`, `resultPresentation.js` and `ChickenDetails.jsx`; none was a software defect beyond the range gate above.

Persistence: unchanged; one savepoint per chicken; duplicate requests are handled by the existing repeated-submission guard (`ai_prediction_service` line about "repeated submission").

## 10. Health and market readiness

Untouched. Health stays Healthy / Not Healthy / Unclear; a provider failure is `provider_unavailable`, never Healthy. `supported_market_ready` still returns false (no verified market criteria are supplied by the scan flow), and market readiness is not inferred from weight.

## 11. Quota behaviour

Existing: circuit breaker, per-provider cooldown, batched observation (one request for the whole group), single selective retry, `quota_exhausted` marks the session FAILED. Unchanged. This work adds zero requests.

## 12. Tests and checks run

| Suite | Result |
|---|---|
| Backend (`pytest tests`) | **1,283 passed** (1,234 before + 49 new), 2 warnings |
| Frontend (`npm test`) | **122 passed, 0 failed** |
| Frontend lint (`oxlint`) | 0 errors; warnings only (existing `avatarIcons.jsx`) |
| Frontend build (`vite build`) | built (about 2 s) |
| Browser test | **Not possible**: no Chrome session connected. The new UI rows were verified by lint and build only, not rendered. |

New tests cover: 17 boundary weights; withheld weights; documented coefficients; the reported 1.4/1.5 kg case and rollback; discontinuity; truncation; outage and breaker independence; all six states; coverage; empty scan; perspective; six-chicken, missing-answer and unsupported-weight scans through the real service; recovery on saved rows.

## 13. Configuration and rollback

- Extrapolation: `ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION=false` restores the 1.6-2.5 kg gate (tested). Range limits: `EXPERIMENTAL_FAT_OIL_MIN_KG` / `_MAX_KG`. Whole feature: `FAT_OIL_ESTIMATION_ENABLED=false`.
- Note for the maintainers: `tests/conftest.py` forces the extrapolation flag to false for every test and its comment still calls that "the production default", although the code default is now true. Tests that need it opt in. Not changed here.
- Rollback of this work: delete the two new services and the added keys/lines in `ai_prediction_service.py` and `ChickenDetails.jsx`; no schema or data migration exists.

## 14. Remaining blockers

No scale-weighed chickens or original failed photographs for measured accuracy and real coverage; no live benchmark run (consumes quota); no rendered browser test; extrapolated fat/oil unvalidated and based on five chickens.
