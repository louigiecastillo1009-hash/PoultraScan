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
