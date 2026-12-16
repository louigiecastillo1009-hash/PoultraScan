# Final assessment integration (2026-12-16)

Nothing committed, pushed or deployed. No AI provider called; the vision call is stubbed in all tests. Coefficients, detector and weight priority unchanged.

## 1. Files modified / created (this task)
- `services/assessment_completeness.py`: new `recover_results(db, chickens)` (in-flow recovery); `recover_missing_fat_oil` (saved-row repair) kept.
- `services/ai_prediction_service.py`: `predict()` now calls `recover_results` before the response is built (replacing the classification-only loop); `_feature_notes` appends experimental depth context when flagged.
- `services/perspective_evidence.py`: `context_enabled()`, `context_notes()`.
- `tests/conftest.py`: explicit configuration (see 8). `tests/test_final_integration.py` (7 new tests).
- `scripts/measure_assessment_resources.py` (new; `scripts/measure_resources.py` untouched), `docs/assessment/final_resources.json`.
- `.env` (git-ignored, local only): `DEPTH_ESTIMATION_ENABLED=true`, `SCAN_DEPTH_CONTEXT_NOTES=true`. `.env.example`: documents `SCAN_DEPTH_CONTEXT_NOTES=false`.

## 2. Gaps found in the previous work (confirmed)
Recovery function existed but nothing called it (it works on saved rows, and the scan path never invoked it). Test config forced extrapolation off with a stale comment. Depth context reached the weight request only as a one-line separation note; the depth diagnostic touched no request. Depth was off in `.env`.

## 3. Root causes (unchanged from the earlier report)
Fat/oil missing for 1.4/1.5 kg: the 1.6-2.5 kg range gate (extrapolation now default ON; verified: with the variable absent, `extrapolation_enabled()` is true, tested under the real default). Missing weight: still not reproducible from the lost photograph; every code path was traced (provider omission/outage/quota, framing statuses, quality tier, disabled flag, misaligned retry); each already has a reason code, an isolating test in `test_individual_assessment.py`/`test_group_assessment_readiness.py`, and none silently drops the chicken.

## 4. Automatic recovery call site
`AIPredictionService.predict` -> after `finalize_isolated` -> `assessment_completeness.recover_results(db, chickens_result)`; for every chicken with a valid weight and no oil computed, it re-runs the same local regression, updates that chicken's existing `AIPrediction` row in its own savepoint, patches the result and totals, re-classifies and marks `recovered_automatically`. Counters go to `obs_meta["completeness_recovery"]`. It does not re-estimate weight, make no request, create no rows. It deliberately skips a chicken whose oil came from another activated model (a failing existing test caught my first version overwriting one). Test: a normal scan with the first fat/oil calculation sabotaged ends complete, recovery spied as called once, DB rows filled, totals correct.

## 5. Flow now
detect -> verify identity -> batched visual assessment (+ selective retry, provider fallback) -> weight selection -> local fat/oil -> completeness validation + automatic recovery -> persistence (savepoints) -> response with `assessment_completeness`, `assessment_coverage`, `perspective`.

## 6. Weight fallback
No new fallback added. Existing and connected: provider chain with circuit breaker/cooldowns, one batched request, one selective retry (only when other chickens got weights; at most 6 crops), opt-in small-frame relaxation `SCAN_VISUAL_WEIGHT_MIN_CROP_PX` (off, unvalidated). A best-frame fallback or a second look would need new capture evidence; not built. Once any weight arrives, fat/oil follow automatically. I did not relax framing rules: no evidence justifies it.

## 7. Independence and range verification
End-to-end under the real default config, review providers raising 429, sockets blocked: six chickens (1.4, 1.5, 1.9, 2.0, 2.3, 2.6 kg) give **all 18 values** (6 weights, 6 fat, 6 oil), correct regression per chicken (allometric for 1.4, 1.5, 2.6; linear for 1.9, 2.0, 2.3), `is_extrapolated`/`model_status=experimental` metadata, stable distinct IDs, totals correct, rows persisted. Boundary weights 0.8-3.4 kg (including 0.9, 1.0, 1.59, 2.51) are asserted in `test_assessment_completeness.py` (table in the completeness report); 3.8 kg stays withheld and is not recovered.

## 8. Test configuration
`conftest.py` now: default runs force extrapolation off (deterministic); `@pytest.mark.app_default_config` removes the override so a test sees the application's real default; the stale comment is corrected. The new entry-point tests use that marker.

## 9. Depth configuration and integration
Flag `DEPTH_ESTIMATION_ENABLED` (off in code/`.env.example` for the 512 MB target; enabled in the local `.env` only). Model present and loads. One depth map per photo, one mask per chicken (`scan_cv/enrich.py`); 6/6 chickens received individual depth features. When `SCAN_DEPTH_CONTEXT_NOTES=true`, each chicken's note in the existing batched request gains: its nearest-to-farthest position, a "do not judge weight from size alone" statement, and a same-size-different-depth flag; morphology (silhouette share, length/width ratio, edge contact, marker scale if any) was already in the note. Tests prove per-chicken association, that the note is sent only with the flag, and that weights in the response are unaffected. No distance, no multiplier, no heavier-if-farther rule. The experimental pathway is distinguishable by its flag; the response does not yet record which notes were sent.

## 10. Resources (this laptop, `docs/assessment/final_resources.json`)
App import 166 MB. Depth: 1-chicken 1.27 s and 6-chicken 1.67 s for the cold load + one map + masks; RSS after use/release about 211 MB (earlier measurement: +129 MB while loaded, 384 ms steady). Local recovery: negligible (completeness classification about 0.03 ms for six chickens). Extra external requests: zero. Not measured: the Render 0.5 CPU/512 MB host, full `predict` latency with real providers. Recommendation: keep depth off in production until measured on the target host.

## 11. Test results
Backend **1,290 passed** (0 failed). Frontend **122 passed**; lint 0 errors; build succeeds. **Browser testing: not performed.** Blocker: the Claude-in-Chrome extension is not connected (tool returned "Browser extension is not connected"); Playwright is not installed in the project. A successful build is not a substitute. The recovery loading state was not built: recovery runs inside the same request before the response, so the client never sees an unfinished card; the "Assessment"/"Camera view" rows in `ChickenDetails.jsx` are unrendered-tested only.

## 12. Before / after (software, synthetic)
Fat/oil/complete coverage on the 0.7-3.6 kg grid: 33.3% -> 90.0% (grid artifact, not field coverage). Entry-point six-chicken fixture: 18/18 values. Omitted-calculation scenario: 0/3 -> 3/3 fat/oil via automatic recovery.

## 13. Still required in the real world
Scale-weighed chickens (panel scenario, distances, angles, with/without depth context), live coverage benchmark with real quota, browser pass on desktop/mobile, Render resource measurement, and extraction results to validate fat/oil (formulas fit five chickens; extrapolation unvalidated).

## 14. Configuration and rollback
`ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION=false` restores the 1.6-2.5 kg gate; `DEPTH_ESTIMATION_ENABLED=false` / `SCAN_DEPTH_CONTEXT_NOTES=false` (or delete the local `.env` lines) turn off depth and context. Recovery rollback: remove the `recover_results` call in `predict()`; no schema change.

## Direct answers
- Normal scanning invokes recovery automatically? **Yes** (tested, spied).
- Valid supported weight still missing fat/oil from a software omission? **Not after recovery**; if recovery itself fails the chicken is marked incomplete with a reason, never complete.
- Fat/oil during provider outage? **Yes** (tested, network blocked).
- Six-chicken fixture gives 18 values? **Yes.**
- Depth enabled for local testing? **Yes** (local `.env`), off in code defaults.
- Relative depth evidence reaches the weight estimator? **Yes, as context words in the existing request, behind an experimental flag.** It is not a formula.
- Perspective accuracy improved? **Unknown; validation pending.** No accuracy claim.
- Browser tests performed? **No** (blocker above).
- Developer can do real-world testing now? **Yes** for coverage and UI; accuracy testing needs a scale.
- Limitations: above, sections 6, 11, 13.
