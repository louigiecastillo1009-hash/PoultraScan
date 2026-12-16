# Detection recovery and assessment reliability (2026-12-16)

Status: implemented, **uncommitted**, nothing deployed. Backend 1,362 tests pass (16 new), frontend 122 pass, lint exit 0, build OK.
No live AI provider was called at any point; no quota was spent. Every scan run below stubs the providers as unavailable, so only
the on-device models ran. Results therefore describe the on-device path, not the live vision path.

## 1. The reported problem, reproduced

The developer photo is `IMG_20261215_152049` (the file on disk is **.jpg** in `Demo-Archive/To Show/Multiple Scan`, not `.webp`).
It shows three white chickens fully inside the frame, plus a slipper and a stand edge that are not chickens.
The production path returned **two** detections. Reproduced offline with the real detector on the prepared 1440x1920 image.

## 2. Stage-by-stage trace (first disappearance)

| Stage | Right chicken |
|---|---|
| Browser preprocessing / decode / EXIF / letterbox / coordinate mapping | not responsible (box maps back to the annotation, IoU 0.92) |
| **Raw detector output** | **present**, best raw score **0.384** |
| **Confidence filter (`min_confidence` 0.5)** | **removed here (first disappearance)** |
| NMS (IoU 0.5) | not responsible (it was already gone; a looser box at 0.281 overlaps it) |
| Size / aspect / duplicate filters | not responsible |
| Tile recovery (12 tiles) | no independent corroboration, added 0; reported `weak_candidates` unresolved only |
| Object verification | the box never reached it (weak boxes were not verified) |
| Vision "missed" signal | never raised: both visible birds were verified locally so the vision model was never asked |
| Count checker | not passed in the scan path, and it never adds a box by design |
| Framing / eligibility / assessment / persistence / API / frontend | not responsible, nothing was dropped there |

Root cause: a real chicken scored below the global threshold, was kept only as weak evidence, and nothing ever tested whether it was a chicken.
The scan was accepted with 2 and the loss left no visible trace.

Evaluation-only reference boxes: `research_local/regression_photos/three_chicken.annotation.json`, read by eye by me (not an independent
annotator). No production code reads it and no code hardcodes a count of three.

## 3. The fix (smallest effective change)

`object_validation.verify_weak` + a call in `pipeline.analyze` (multiple-chicken scans only):

- Takes uncovered weak boxes (between `weak_floor` 0.25 and `min_confidence` 0.5), best first, at most `weak_verify_max` = 2.
- Skips any that overlap or sit inside a box that already has a decision, accepted **or rejected** (so a rejected stand is not
  proposed again) or an earlier weak candidate (one bird is not counted twice).
- Verifies them with the **on-device classifier only**: no provider request, no quota, no outage dependency.
- Only `VERIFIED_CHICKEN` is added, flagged `weak_verified`. The detector score is not rewritten. A verified weak box is no
  longer labelled `LOW_CONFIDENCE`. An unverified one is **not added, does not block the scan**, and is recorded in
  `count_audit.weak_verification`; it raises the existing `POSSIBLE_MISSED` notice.
- Persisted as `detection_basis: weak_detector_verified` and shown on the result card, so it is auditable.
- Rollback: `SCAN_WEAK_VERIFICATION=false` restores the previous behaviour exactly.

Not changed: global confidence, NMS, equipment rejection, semantic verification, group framing, adaptive visibility, max-six rule,
regression coefficients and ranges, truncation policy, completeness recovery, health and market-readiness logic, theme.
Not done by design: no retraining, no new provider, no AI-reported count is accepted without a localised box.

## 4. Evidence

Criteria were fixed before the run (`scripts/evaluate_weak_verification.py`): A1 zero additions on zero-chicken photos;
A2 no more than +1 over-count per image; A3 exact-count agreement must not drop; A4 at most 2 extra classifier calls per scan.

**Hand-labelled set, 149 usable photos of 178** (29 excluded: unsure labels or unreadable). Count-level labels by one person, no
boxes, inspected repeatedly in earlier tasks, so this is **not fresh independent validation** and gives **no box-level
precision/recall**.

- Additions: **0** on all 149. Exact-count agreement 125 -> 125; over-counted images 7 -> 7. A1-A4 all pass.
- 22 weak candidates were examined; the classifier rejected all of them (equipment, humans, other birds, empty scenes included).
- Mean 2.7 s per photo with providers stubbed.

**The catch:** this set has almost no multi-chicken photos with a missed bird (52 labelled chickens in total), so it demonstrates
*no false additions* but cannot demonstrate *recall*. Recall evidence is two real photos only:

| Photo | Off | On | Judgement |
|---|---|---|---|
| Three-chicken photo | 2 | **3** | added bird is the real right chicken (IoU 0.92 vs reference) |
| Six-chicken photo | 1 | 2 | added box is a real upright chicken (weak 0.39); barrel, feeder, shoes, shadows not added |
| Five top-down photo | 2 | 2 | unchanged |
| 6 other Multiple Scan frames, 12 other photos | unchanged | unchanged | no change, no false additions |

Two chickens in the six-chicken photo have no detector box at all (not even at 0.25). That is a detector limit this change cannot fix.
Two photos give a weak signal that this is correct, not proof that it generalises. Keep it on for local testing and gather more
multi-chicken photos with boxes before treating the rate as established.

## 5. Active runtime check (no secrets printed)

- Frontend Vite dev server is running on `:5173`; **no backend is running on `:8000`**. The frontend `.env` points
  `VITE_BACKEND_URL` at the **deployed Render backend**, which does not have this change. A browser scan from this machine today
  would hit the old deployed code and would use live provider quota.
- Detector: backend `models/chicken_counter.onnx` and frontend `public/models/chicken_counter.onnx` have the same size (12,238,769 B)
  and the same SHA-256 prefix (`907f7cf0e7f7dcf5`), so browser and backend run the same weights. Backend mode `legacy`, version `legacy`.
- Service worker is disabled in dev (`devOptions.enabled: false`). The production build uses `autoUpdate`, `skipWaiting`,
  `clientsClaim`, `cleanupOutdatedCaches`, so stale-build risk exists only for a deployed build, not this dev server.
- Git HEAD `c1a5ae4`; all of this work is uncommitted on top of it.

## 6. Diagnostics

`scripts/diagnose_detection_stages.py PHOTO [--annotation FILE]` writes a six-panel sheet (reference, raw before NMS, production
filter+NMS, weak floor, object verification, final) to the git-ignored `research_local/diagnostics/`. Not a production image.
Private photos live in the git-ignored `research_local/regression_photos/`; none is committed.

## 7. Tests added (`tests/test_weak_verification.py`, 16)

Verification flag and `LOW_CONFIDENCE` waiver; unverified weak box never added; classifier unavailable never blocks; no provider
request; duplicate of an accepted bird; rejected object not re-proposed; two boxes on one bird give one candidate; cap of two;
three-bird pipeline; equipment-like weak box with scan still READY; one-chicken photo; rollback flag; single-chicken mode ignores weak
fragments; provider outage never reads as a framing problem; the real photo (skipped when the photo is absent) matching all three
reference boxes at IoU >= 0.7.

## 8. Answers to the 27 questions

1. **Why two, not three?** The third bird scored 0.384, below the 0.5 filter, and nothing verified weak boxes.
2. **In the raw YOLO output?** Yes.
3. **Confidence?** 0.384 best (a looser box scored 0.281).
4. **Removed by NMS?** No; the confidence filter removed it first.
5. **Merged with another box?** No.
6. **Verification?** It never reached it; now it does, locally.
7. **Framing?** Not involved. Verified, it is `READY` and FULL visibility.
8. **Coordinates?** Correct; the box matches the reference at IoU 0.92.
9. **Assessment/persistence?** Not involved; the box simply never existed there.
10. **Frontend?** Not involved. It renders what the backend returns; a card row now marks weak-verified birds.
11. **Now three verified?** Yes, 3 verified, 3 ready, 0 provider calls (on-device path).
12. **Complete measurements for how many?** Not measured end to end here: weights come from the prediction service, which needs the remote DB and providers. Geometry/visibility for all three is FULL.
13. **Six-chicken photo?** With providers stubbed: 1 -> 2 (real bird added). The earlier live-vision result is not reproduced here; two birds have no detector box.
14. **Equipment safeguards?** Unchanged; rejected equipment is not re-proposed; the classifier rejected every weak equipment box in the 149-photo set.
15-19. **Identical weights, raw weights, default weights, independent evidence, depth, fat/oil per valid weight:** unchanged from the previous task (`ADAPTIVE_VISIBILITY_AND_INDIVIDUAL_ASSESSMENT.md`): identical 1.5 kg values came from the one-decimal truncation policy with the raw value kept; no default or group-average weights; depth is relative only. **Not re-measured on the three-chicken photo** (needs the full service).
20. **Does recovery execute?** Detection recovery ran (12 tiles) and added 0; weak verification is what recovered the bird. Assessment completeness recovery is unchanged and covered by existing tests.
21. **Quota exhaustion?** The new step uses no provider. Existing behaviour: provider failure gives `UNVERIFIED_OBJECTS`/verification wording, never "move closer"; verified birds are kept (tested).
22. **Boxes, counts, history in sync?** Same detection list feeds boxes, counts and persistence. Verified live end to end: **no**.
23. **Resource overhead?** At most 2 extra on-device crops per scan; wall time on the real photos is within noise (e.g. 5.3 s vs 5.1 s). RSS not re-measured.
24. **Browser tests?** **Not run.** The dev frontend targets the deployed backend (no local backend, old code, live quota). Needs a local backend with mock providers.
25. **Not validated:** recall on a larger independent multi-chicken set; live-vision interaction; end-to-end weights for this photo; browser flow; RSS for 1/3/6 chickens.
26. **Ready for local testing?** Yes, with the caveats in section 4; start a local backend and set `VITE_BACKEND_URL` to it first.
27. **Rollback:** `SCAN_WEAK_VERIFICATION=false`.

---

# Addendum: secondary-vision localization and TTA recovery (2026-12-16)

Status: implemented, **uncommitted, disabled by default**. Backend 1,441 tests pass (77 in `tests/test_secondary_vision.py`). No live provider
request was made; no quota spent. `backend/.env` received the new keys (all off); `.env.example` was not touched.

## Audit (what already existed, reused)
| Component | State |
|---|---|
| Primary YOLO (`scan_cv/detector.py`), NMS, equipment/false-positive filters | implemented, unchanged |
| Weak-candidate verification (`verify_weak`, `SCAN_WEAK_VERIFICATION`) | implemented, unchanged |
| Tiled recovery (`scan_cv/recovery.py`) | implemented, unchanged (earlier experiments: no broad gain) |
| Object validator (`object_validation.validate`: local classifier + provider chain) | implemented, **reused** for every recovered candidate |
| Provider chain (`utils/chicken_verifier.ask_objects`), circuit breaker, single-flight (`ai/resilience.py`), `ChatCompletionsProvider` | implemented, **reused** |
| Dedicated second OpenRouter key (`OPENROUTER_VISION_*`, `ai/dual_vision.py`, evidence checks, no boxes) | implemented, **reused as the key fallback**; it never produced boxes |
| Whole-scene bounding-box proposals, coordinate adapters, targeted crop recovery, TTA | **missing, now added** |
| Assessment completeness recovery, weights, fat/oil, persistence, history, frontend rendering | implemented, unchanged; recovered chickens enter the same list |
| PIO / GEL models | rejected earlier, not touched |

## Root cause on the failure photos (stage evidence, `scripts/diagnose_detection_stages.py`)
Six-chicken photo (6 visible, hand-drawn references): the standard pass has **no box at all, even at 0.10**, for the bird facing left on the right and for the bottom bird;
the two centre birds share one merged box; production final = 2. Five top-down photo: the detector does box most birds (>= 0.5), but the
on-device classifier leaves them UNCERTAIN (providers stubbed), so only 2 survive offline; in production the provider chain verifies. So misses
come from two different stages: (a) no detector box (needs another view or a locator), (b) identity not settled (needs the provider chain).

## New pipeline stages (multiple-chicken photos only)
`primary YOLO -> weak verification -> tiled recovery -> object validation -> [TTA recovery] -> [secondary vision proposals] -> final`

* `scan_cv/tta.py` (`SCAN_TTA_ENABLED`, default **false**): the same loaded detector on 90/180/270 degree rotations and a flip at the weak floor, boxes mapped back
  (exact inverse, tested per transform). A rotated-pass box under 0.5 needs a second transform to agree; everything is only a candidate and must be verified.
  **Measured offline** (`scripts/evaluate_tta_offline.py`): rotated passes box birds that have no standard-pass box (six-chicken photo: bottom 0.92 at 90 degrees, right 0.56;
  five-bird photo: right-bottom 0.87 at 180 degrees). Free local compute, but 4 extra detector passes (about +1 to 2 s on this machine; **Render not measured**).
* `scan_cv/secondary_vision.py` (`SECONDARY_VISION_*`, default **off**): one bounded request returns structured proposals
  `{visible_count, missed_candidates[{candidate_id,bbox,visibility}], scene_uncertain}`. Internal convention `[x_min,y_min,x_max,y_max]` becomes original pixels
  (`normalised/1000 x size`; on 1920x1080, `[280,350,450,590]` gives `[538,378,864,637]`, tested). Adapters: `xyxy_1000` (requested in the prompt), `yxyx_1000`
  (Gemini native), `xyxy_unit`, `yxyx_unit`, `xyxy_px`. The format is **configured, never guessed**, and an inverted box is rejected, not swapped.
  Validation: JSON only (no number scraping from prose), required fields, id uniqueness, bounds (1% overshoot clamped), minimum/maximum area, shape,
  candidate cap. `visible_count` is advisory and never becomes the count. The photo is sent once (long side <= 1280, JPEG 85); accepted boxes go in the text,
  not painted on the photo (an overlay would hide the missed birds).
* `scan_cv/secondary_recovery.py`: duplicate resolution (IoU >= 0.5, or containment **and** similar size; accepted *and* rejected boxes, so a rejected barrel is not
  re-proposed), then pathway A targeted YOLO on an original-resolution crop (+25% context, the existing threshold, weak boxes still need verification), then
  pathway B vision-only (**experimental, `SCAN_SECONDARY_VISION_ONLY=false`**; confidence is **None**, never fabricated; optional reliable-mask refinement), then
  the existing validator. Only VERIFIED_CHICKEN is added; unverified candidates never block the scan.
* Provenance (internal): `detection_source` is one of `primary_yolo`, `weak_candidate_recovery`, `tta_recovery`, `targeted_yolo_recovery`, `independently_verified_vision_recovery`;
  `recovery` keeps the proposal box and `confidence_source` (`targeted_crop`, `tta_pass`, `none`); persisted as `detection_basis`; the audit is in `count_audit.secondary_vision` and `.tta`.
  Sources are not calibrated against each other. The farmer UI is unchanged (it draws `box_norm` for every verified chicken).

## Activation, quota, failure behaviour
`SECONDARY_VISION_MODE=adaptive`: group photo with >= 2 verified birds, or unresolved recovery / unverified weak candidate / provider "missed" suspicion / unresolved candidates.
`always` = controlled group-verification runs. `off` disables. A detector miss leaves no local trace, so "group photo" is itself the trigger: **this rule is unvalidated**.
Max 1 request per scan (all proposals in one response), 0 retries, daily process budget (`SECONDARY_VISION_DAILY_BUDGET`, default 40, in-memory), 20 s timeout, one request at a time,
circuit breaker per model, `:free` model required unless `SECONDARY_VISION_FREE_ONLY=false`. Quota, timeout, auth, malformed, unavailable, budget and busy all return a status and the scan continues
with its local detections. A second key does **not** add quota: OpenRouter's free limit is per account. Gemini is supported only by explicit `SECONDARY_VISION_PROVIDER=gemini`
(it then spends the assessment quota). Verifying recovered candidates through the existing provider chain is **off** (`SCAN_SECONDARY_VERIFY_WITH_CHAIN`): one extra batched call when on.

## Offline evidence (`scripts/evaluate_secondary_recovery.py`)
Proposals are SIMULATED from my hand-drawn references (jitter 6%, 3 seeds); identity verification is the on-device classifier only. This measures what the pipeline does with good or bad
proposals, **not** whether a real vision model can produce them. References were drawn by me, not an independent annotator, and these are the same photos that motivated the work (no held-out set exists).

| Photo (refs) | Baseline TP | TTA only | A | A+B | TTA+A+B | equipment FP |
|---|---|---|---|---|---|---|
| Six-chicken (6) | 1 | 2 | 1.7 | 2.7 | **3.7** | 0 |
| Five top-down (6) | 2 | 2 | 2 | 2 | 2 | 0 |
| Three-chicken (3) | 3 | 3 | 3 | 3 | 3 | 0 (no regression) |

Equipment proposals (barrel, wheel stand, shoes, tyre) and re-proposals of accepted birds were rejected in every run. The ceiling is the on-device classifier: it verifies few real birds
(five top-down: none of the 4 missed birds recovered). Whether the provider chain closes that gap is **not measured**. Pathway B and TTA never bypass the validator.

## Not done / unknown
Live model capability (can it localize?), its coordinate behaviour, token cost, Render latency and memory for TTA, recall and precision on independent photos, chain-verified recovery, browser end-to-end.
Live plan (needs authorization): provider OpenRouter, a `:free` model with image input chosen from OpenRouter's model list; at most 6 requests (3 failure photos x 2 repeats), about 1.5k input + 0.5k output tokens each;
criteria: valid JSON, boxes with IoU >= 0.5 against references, no equipment, count of verified birds.

## Environment and rollback
```
SECONDARY_VISION_ENABLED=false  SECONDARY_VISION_PROVIDER=openrouter  SECONDARY_VISION_API_KEY=(blank = OPENROUTER_VISION_API_KEY)
SECONDARY_VISION_MODEL=(a :free vision model)  SECONDARY_VISION_MODE=adaptive|always|off  SECONDARY_VISION_MAX_CALLS_PER_SCAN=1
SECONDARY_VISION_MAX_OUTPUT_TOKENS=512  SECONDARY_VISION_TIMEOUT_SECONDS=20  SECONDARY_VISION_DAILY_BUDGET=40
SCAN_TTA_ENABLED=false  SCAN_SECONDARY_TARGETED_YOLO=true  SCAN_SECONDARY_VISION_ONLY=false  SCAN_SECONDARY_VERIFY_WITH_CHAIN=false
```
Rollback: `SECONDARY_VISION_ENABLED=false` and `SCAN_TTA_ENABLED=false` (the defaults) restore the previous pipeline exactly (tested: no localizer means the stage never runs).
Local trial: `python scripts/local_dev/local_server.py --mode mock` with `SCAN_TTA_ENABLED=true` costs nothing; add `SECONDARY_VISION_ENABLED=true` only for the authorised live run.
