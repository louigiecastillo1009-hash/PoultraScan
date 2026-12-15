# Chicken object validation (false positives, missed chickens, honest counts)

Status: implemented, tested (mocked + real-image local stage + a small live-vision sample). Real-world accuracy is **not**
established: see "What is NOT known". Nothing here is committed, pushed or deployed.

## 1. Root cause of the reported failures

| Symptom | Cause (verified in code and by measurement) |
|---|---|
| A circular equipment stand became "Chicken 1", got Unclear health, no weight, and was saved | The detector is single-class ("most chicken-like thing"). On 21 equipment photos it boxes equipment at the 0.5 threshold. The only per-photo recognition check, `scan_cv/recognition.py::local_verdict`, took `max(whole-image score, best-crop score)`: **one real chicken (or the whole-image score) confirmed the photo and every other confident box was kept** (`counting.resolve` keeps confident boxes in multi-chicken scans "with no per-box classifier cost"). Nothing downstream asked "is this box a chicken?": `Unclear` health and missing weight are *measurement/health* outcomes and never remove a record. `DetectionService` then persisted one `DetectedChicken` per box. |
| Seven detections, zero ready, "Adjust camera" on every chicken | (a) **Live count:** the browser and the backend's live path applied the six-chicken rule to the *raw candidate* count, so six chickens plus a bucket = 7 = refused before any verification. (b) **"Ready" was one global flag** built from every per-box concern: any single edge-touching box, any overlapping pair or a count over six turned the whole scene "not ready". (c) **Per-box framing labels repeated a scene-level fact**: measured on 37 real multi-bird photos (172 boxes), 51 boxes were `INSUFFICIENT_FRAMING:small` and 32 `PARTIALLY_VISIBLE`; 10 of 37 photos had *zero* "ready" boxes. (d) The overlay printed `N detected · M ready` and drew every provisional box as a green "Chicken detected". |
| A real chicken with no box | Not caused by decoding: the browser and backend model files are byte-identical (`sha256 907f7cf0…`), use the same single-class decode, 640 letterbox (pad 114), 0.5 confidence, NMS 0.5 and the same box filters. It is the detector's recall limit (small, occluded or unusual birds), plus the live tracker dropping a box after a single missed check. The backend already has bounded tiled recovery; this work adds a vision-triggered recovery request (below). The *deployed* browser model cannot be inspected from here: only the local copies were compared. |
| Why the scan was saved | `/validate` accepted it (`accepted = any detection valid`), and `detect_and_count` saved every returned detection. |

## 2. Architecture (one pipeline, no duplicated validator)

```
camera / upload
  -> detector (existing YOLO, unchanged)                 candidates, never "chickens"
  -> [live only] browser candidates: tracking, global guidance, per-box problems   PROVISIONAL
  -> capture one frame (selected, never streamed to a cloud AI)
  -> backend: detector + existing tiled recovery + counting.resolve
  -> scan_cv/object_validation.py   <- the Chicken Object Validator (final photos only)
        2   local screen         malformed / near-identical boxes removed (overlapping real chickens are kept)
        2b  on-device classifier can VERIFY (score >= 0.70), never REJECT
        3   ONE batched vision request: photo with numbered boxes, strict schema, per-candidate verdict
        3b  <= 3 wider-context second looks (uncertain candidates + rejections of boxes the detector was >= 0.85 sure of)
        4   vision says "unboxed chicken?" -> the detector's own bounded tiled recovery; only NEW boxes are validated
  -> verified set -> group limit (>6 VERIFIED -> smaller group) -> weight/health/fat/oil -> persistence
```

States (`VERIFIED_CHICKEN`, `NOT_CHICKEN`, `UNCERTAIN_OBJECT`) are **independent** of measurement readiness
(`validation_status`, `weight_eligibility`) and health (`Healthy / Not Healthy / Unclear`). A verified chicken whose weight
is unavailable stays a chicken (`tests/test_object_validation.py::test_a_verified_chicken_keeps_its_identity_when_it_cannot_be_measured`).

* **Provider failure is not a verdict.** Timeout, rate limit, quota, outage, malformed JSON, missing or unexpected ids,
  conflicting duplicate answers: candidates stay `UNCERTAIN_OBJECT` (source `provider_unavailable`), the scan is blocked with
  "Unable to verify all chickens. Please scan again." and **nothing is saved**. Chickens the on-device classifier verified keep
  their state. Provider errors go to backend logs only.
* **The model never creates chickens.** It returns verdicts per *existing* candidate id; ids it invents are ignored, silent
  ids become uncertain, and "a chicken is missing" only triggers the detector's own bounded recovery. No box or count comes from it.
* **Reuse, not a new pipeline:** `utils/chicken_verifier._ask_models` (existing Gemini chain, then OpenRouter), the existing
  per-process rate limiter and a result cache (validate-then-save asks once). One new helper, `ask_objects`.
* **Persistence guard:** `DetectionService._require_verified` refuses to save unless every detection is `VERIFIED_CHICKEN`
  and the count matches. Diagnostics for rejected candidates are stored only inside `ScanPhoto.detection_audit`, never as chickens.
* **Rollback:** `SCAN_OBJECT_VALIDATION=false` restores the previous behaviour without a deploy of code.
* **Live frames are untouched by the validator**; their boxes are provisional. `live_candidate_limit = 12`: 7-12 live
  candidates still allow a verification capture ("Some detections need verification"); more is "too crowded".

## 3. Live (browser) layer

Changes in `frontend/src/pages/ai-scan/`: one scene message (light, steadiness, size band) and per-box problems only for
cut-off / overlapping boxes; scene-level framing labels no longer repeated on every box; provisional boxes are neutral
("N possible chickens"), never green "Chicken detected"; a chicken hidden for one check stays on screen (no flicker) and
is dropped after longer; a stationary object stays provisional however many frames it appears in. Auto-capture needs a steady
scene but no longer needs every box measurement-ready; it still fires once and re-arms only after the scene stops being ready.

A browser-side chicken-vs-object classifier was **not** added. The only existing one (`models/chicken_gate.onnx`, MobileNetV2,
14 MB) is *measured* to be blind to most real chickens (median score 0.00 on white broilers, 0.04 on flocks) so it can confirm
but never reject; shipping it would add a 14 MB download and per-box inference on phones for a ~16-34% local-verification
rate and no measured benefit on phones. Verification therefore happens after capture.

## 4. Measurements (what was and was not measured)

Raw reports: `docs/object_validation/benchmark_offline.json`, `benchmark_live_providers_down.json`.
Reproduce: `python scripts/evaluate_object_validation.py [--live]`.

**Caveats that apply to every number below.** Labels are self-labelled by looking at the photos (not an independent
annotator) and have no boxes, so precision/recall are *count-level approximations*. 178 photos, many categories with 6-50
images: small samples. "Composites" are synthetic (a clear chicken photo beside an equipment photo). Segmentation was off in both
pipelines. Latency/RSS are from one Windows CPU machine, single-threaded, not the production instance.

**Credentials.** The first runs (offline table and the 401 run below) happened while the local Gemini key and the OpenRouter key were
dead (HTTP 401; see AI_PROVIDER_DIAGNOSIS.md). After the Gemini key was repaired, the live run below measured the real vision stage on a
small sample.

### Offline, 178 labelled photos + 8 synthetic composites (no vision provider = "safe mode")

| Metric | Existing | Improved (local stage only) |
|---|---|---|
| Non-chicken photos saved as chickens (of 110) | 27 | 1 |
| Invalid completed records (chickens that do not exist) | 38 | 2 |
| Extra "chickens" reported / count precision (count-level) | 257 / 0.152 | 8 / 0.805 |
| Missed chickens / count recall (count-level) | 6 / 0.885 | 19 / 0.635 |
| Exact count accuracy / count MAE (149 scored photos) | 0.336 / 1.765 | 0.839 / 0.181 |
| Legitimate chicken scans rejected (of 39 labelled >= 1) | 21 | 30 |
| Unresolved ("Unable to verify") scans | 0 | 114 |
| Usable, correctly counted scans | 11 | 8 |
| Latency mean / p95 (ms) | 657 / 1298 | 667 / 1413 |
| Peak RSS (MB) | 170 | 170 |
| Synthetic chicken-beside-equipment (8): extra chickens | 7 | 0 |

How to read this: the existing numbers are the pipeline when the vision check is silent (it then accepts every confident box,
which is also what happens during a provider outage). The improved numbers are what the validator does with **no** vision
verification: it removes non-chicken objects and saves almost nothing wrong, but it cannot verify 84% of candidate boxes
(417 of 498; the on-device classifier verifies only 16%), so most multi-chicken scans end "unresolved" and usable scans
**fall** (11 -> 8). A correct "improved" number needs working providers.

The single improved false save is `brown_red_hen/09.jpg`, which I labelled 0 chickens: the on-device classifier scored two boxes
>= 0.70. That is the known local false-verify rate (2 of 103 non-chicken boxes in the earlier measurement).

### Live run with WORKING vision (2026-12-15, Gemini credentials repaired; see AI_PROVIDER_DIAGNOSIS.md)
`python scripts/evaluate_object_validation.py --live --limit-per-category 6 --composites 6` (93 real photos: 26 with live chickens,
48 labelled "no live chicken", + 6 synthetic composites). Raw: `benchmark_live_before_depiction_fix.json`, `benchmark_live_after_depiction_fix.json`.
The 26 photos with chickens are few: treat every ratio as indicative, not as a measured accuracy.

| Metric | Existing | Improved, before depiction fix | Improved, after depiction fix |
|---|---|---|---|
| Count precision / exact-count accuracy | 0.371 / 0.770 | 0.500 / 0.851 | **0.717 / 0.892** |
| Extra chickens reported / count MAE | 56 / 0.797 | 33 / 0.486 | **13 / 0.216** |
| Missed chickens | 3 | 3 | 3 |
| Non-chicken photos saved (of 48) / invalid records | 1 / 3 | 3 / 10 | **2 / 6** |
| Usable, correctly counted scans (of 26) | 8 | 12 | 12 |
| Legitimate chicken scans rejected (framing rules) | 14 | 13 | 13 |
| Unresolved scans | 0 | 1 | 0 |
| Provider requests / scan | 0.54 | 1.22 | 1.33 |
| Latency mean / p95 (ms) | 2376 / 5081 | 3763 / 9722 | 3347 / 8594 |

What this shows, and does not:
* With vision working, the old pipeline already rejects photos that contain no chicken at photo level, so pure-object photos were
  not saved by either pipeline (equipment, people, other animals, other birds, empty scenes: 0 saved). The improved pipeline's
  measurable gain is in **counting**: far fewer extra boxes counted (56 -> 13) and more exact counts (0.77 -> 0.89).
* The remaining "invalid" records are **depictions of chickens** (a painting, an illustration). Before the fix the vision model verified
  them as chickens, even writing reasons such as "Illustration of a complete rooster" and, once, "White pigeon, not a chicken" next to a
  "chicken" classification. The fix (`depiction` field + `_trusted()` consistency guard in `parse_response`, which can only move a verdict
  away from "verified") cut invalid records 10 -> 6. **It did not close the gap:** `native_free_range/02.jpg` (a painting of hens) is still
  accepted with 5 chickens, and `empty_scenes/10.jpg` with 1. These photos are also the ones that exposed the problem, so the improvement
  is in-sample.
* The synthetic composites (6) showed no difference (neither pipeline over-counted); the stand-beside-chicken benefit still rests on the
  8-composite offline run.
* Existing provider chain behaved: Gemini returned 429 / 503 on `gemini-2.5-flash` five times and the chain fell through to the next model,
  with 0 unresolved scans.

### Earlier run, providers returning 401 (kept for the record)
Existing: 5 non-chicken photos saved as chickens, 7 invalid records, 56 extra chickens (48 real photos + 6 composites). Improved: provider outage handled fail-safe: nothing saved, "Unable to verify all chickens. Please scan again.", 32 scans unresolved, 7 legitimate scans rejected. That run measured the outage path, not vision accuracy.

### Not measured

* Vision-verdict precision/recall at box level (only count-level proxies exist), recovery success rate, behaviour on live smartphone video.
* Real smartphone live-camera performance (CPU, memory, FPS) and the tracker on real video: only the pure logic is unit-tested.
* Measured-distance validation: no photographs at known distances exist (`DISTANCE_ROBUSTNESS.md` has the earlier evidence); the
  1 m / 1.5 m / 2 m / 3 m figures remain *proposed* guidelines and no code treats box size as metric distance.
* Browser (Playwright / real-phone) tests: none were run; see the report for what was and was not exercised.

## 5. Left unchanged on purpose

Weight / fat / oil regressions and formulas, depth, health screening, market readiness, research-data approval, the production
detector and the PIO candidate (`models/candidates/poultryscan_pio_yolo_v1.onnx`, not loaded, not activated; see
`PIO_MODEL_EVALUATION.md`: rejected on side views; no verified overhead *smartphone* set exists to justify a hybrid).
Backend `valid`/`validation_status` semantics are unchanged: a verified chicken that is too far still gets no weight, and a scan
is accepted when at least one chicken is measurement-ready. **Open decision for the owner:** 10 of 37 real multi-bird photos have
zero measurement-ready chickens, so such scans are asked to be retaken even when every chicken is verified. Whether a
"verified, count + health screening only" outcome should be accepted is a product/science decision, not changed here.

## 6. Tools

* `scripts/evaluate_object_validation.py` before/after benchmark (offline by default; `--live` sends images to the configured providers).
* `scripts/review_history_candidates.py` READ-ONLY list of saved chickens with the failure's signature (Unclear health + no weight)
  for human review. It edits and deletes nothing; the signature is a hint (real chickens can also be Unclear).
* `scripts/collect_hard_negatives.py collect|finalize` hard-negative collection with human-only labels and a photo-hash dev/test split.
  No training, no downloads. Whether a targeted mixed-domain training run is justified depends on the hard-negative rate in real
  scans, which cannot be known until validated scans accumulate.
