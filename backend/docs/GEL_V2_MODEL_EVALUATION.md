# GEL-assisted YOLO V2 — model evaluation

Date: 2026-12-16. Nothing here was committed, pushed, deployed or activated. `models/chicken_counter.onnx` and PIO V1 are byte-unchanged
(SHA-256 `907f7cf0…` and `69fb8f88…`). No AI-provider call was made. All numbers below were produced by the scripts listed in section 23 and are stored in
`docs/gel_v2/evaluation/` (`summary.json` is the machine-readable digest; `verdict.json`, `analysis.json`, `analysis_tables.md` hold the detail).

## 1. Executive summary

**Decision under the frozen, pre-registered rule: REJECTED** (brief label: *Decision D*).
The only failed clause is the validation acceptance floor in `selection_rule.yaml`: recall on `val_selection` **0.661 < 0.70** and exact count (1–6 birds)
**0.597 < 0.60**. Every other clause holds: 8/8 GEL-test guards at both threshold sets, the PIO-test guard, all resource guards, and PyTorch/ONNX parity.

What the evidence says, in plain terms:

* On the held-out **overhead GEL** test (150 images, same 18 cameras, different camera-days) GEL V2 is far better than both other detectors at counting 1–6 birds
  (exact 77.8 % vs PIO V1 25.0 % vs original 9.7 %). Part of that gap is in-domain adaptation: V2 trained on other days of the same GEL cameras, V1 never saw GEL.
* On the PIO held-out test GEL V2 is **no better than PIO V1** (F1 0.861 vs 0.860; exact 1–6 0.564 vs 0.574).
* On the 454 **photo files stored by the application** (about 10 repeated stock/marketplace-style scenes and their tiles, so far fewer than 454 independent photos; side/close-up views, unlabelled) GEL V2 finds **fewer** birds than the original detector
  (127 photos where the original finds birds and V2 finds none) and its extra boxes are mostly on feet and legs. No smartphone benefit is shown; a regression is suggested.
* No equipment false-positive evidence exists and none was invented.

GEL V2 must not be activated. It is not a smartphone model.

## 2. Artifact inspection (`models/candidates/`)

All 16 files in `SHA256SUMS.txt` verify (`sha256sum -c`). `poultryscan_gel_yolo_v2.onnx` `b0ae9ea05be8329c…`, 11.67 MB, opset 17,
input `images (1,3,640,640) float`, output `output0 (1,5,8400)`, one class. `.pt` and `_final.pt` are identical (`72a0c187…`). `_last_resumable.pt` holds optimizer+EMA at epoch 49.
Metadata: YOLOv8n from COCO `yolov8n.pt` (sha `f59b3d83…`), Ultralytics 8.4.87, torch 2.11 cu130, Tesla T4, seed 42, AdamW lr0 0.001, cosine, close_mosaic 10.
**Overwrite warning:** extracting the ZIP replaced three *tracked* PIO V1 files (`args.yaml`, `results.csv`, `preparation_report.json`) with the GEL V2 versions
(the generic names collide). The PIO V1 originals were recovered from `git HEAD` into `docs/gel_v2/evaluation/pio_v1_artifacts_from_git_HEAD/`; the working-tree files were left as extracted.
Metadata gaps: no per-epoch wall-clock log other than `budget_epoch_seconds.json`; the pilot's (8-epoch) results were not kept as a separate record, and the `full` session
shows `resumed: false`, i.e. the full run restarted from scratch rather than continuing the pilot (harmless; 50 epochs completed in one session, 2,389 s).

## 3. Completed training

**50 of 50 epochs. Stopped by maximum epochs** (patience 12 never triggered, 2 h budget not approached: 2,361 s of epoch time ≈ 0.66 GPU-h).
Selected checkpoint (pre-registered score `0.5·F1 + 0.5·exact(1–6)` on `val_selection`): **`last.pt` (epoch 50)**, score 0.6887; Ultralytics' own `best.pt` scored 0.6832; `epoch45` 0.6851.

## 4. Training behaviour (`results.csv`, `training_curves.png`)

Epoch 50: train/val box loss 1.055/1.173, cls 0.472/0.566, dfl 0.905/1.007; P 0.943, R 0.659, mAP50 0.667, mAP50-95 0.443 (best mAP50-95 0.445 at epoch 47).
Validation losses were still creeping down at the end (min box loss epoch 46), the train–val box gap is only 0.12, so **no overfitting**. The step at epoch 41 is the planned
`close_mosaic`. mAP50-95 slope over the last 20 epochs: +0.0006/epoch; validation recall was 0.654 at epoch 15 and 0.659 at epoch 40 — a plateau. More epochs would add little;
the limit is data representation (crowded scenes, domain), not training length. Retraining is **not** recommended on this evidence.

## 5. ONNX parity

PyTorch (Ultralytics preprocessing) vs ONNX through the application's `scan_cv.detector`, 50 stratified validation images (8 empty, 1–6 birds, crowded): counts identical on 41/50,
mean |count difference| 0.3, max 5 (a crowded image); matched boxes 99.6 % of PyTorch / 99.1 % of ONNX boxes at IoU ≥ 0.5, mean matched IoU 0.988, mean confidence gap 0.004.
Passes the 0.95 rule. The notebook's own check was 20/20. Independently, the laptop re-run of the `.pt` on `val_selection` reproduces Kaggle's numbers exactly (P 0.951, R 0.6614, F1 0.7802, exact 0.5972, 1/8 empty flagged).

## 6. Three-model benchmark

Identical 150 GEL test images and 120 dev images, the application's own detector path, one model per process, silent fallback disabled (every dump records `mode`, path and sha;
`report` aborts if a dump was not produced by the intended detector). Baseline dumps were verified against the current model hashes.

## 7. Benchmark integrity

* Frozen order respected: thresholds chosen on **dev only** (conf 0.35 / NMS 0.45 for both candidates, original 0.25/0.45 with the precision constraint unmet), then test, then PIO test.
* Rule file hash `3331227b…` is identical in the repo and in the dataset ZIP sent to Kaggle; no edit after freezing.
* **Disclosure 1 — evaluator bug fixed after test results were seen.** The first `decide()` omitted the clause "full-training acceptance on val fails ⇒ REJECTED" and reported
  *EXPERIMENTAL – LIMITED DOMAIN* until it was corrected. The code was corrected to follow the rule text verbatim (stricter, not looser) and a regression test was added. The rule itself is unchanged.
* **Disclosure 2 — dev/test share a component.** Under all-pairs, transitive grouping (camera-day + dHash-256 Hamming ≤ 6 + identical bytes) **16 of the 150 test images** share a component
  with dev images (linked through cam12 2024-05-16 frames). Excluding them (134 images) changes GEL V2 negligibly (F1 0.734 vs 0.747, exact 1–6 0.781 vs 0.778; PIO V1 0.675/0.250).
  Dev was only used to freeze two thresholds, and V2's thresholds make almost no difference (below), so the effect on the verdict is nil. A fresh independent test set is still advisable before any activation.
* GEL test images come from the same cameras/houses as GEL training (different camera-days): this is not a new-farm test.

## 8. Results — GEL overhead, held-out TEST (150 images; 72 with 1–6 birds). Frozen thresholds

| metric | original | PIO V1 | GEL V2 |
|---|---|---|---|
| precision | 0.772 | 0.935 | **0.978** |
| recall | 0.240 | 0.540 | **0.604** |
| F1 | 0.367 | 0.684 | **0.747** |
| mAP50 / mAP50-95 | 0.253 / 0.137 | 0.552 / 0.365 | **0.600 / 0.410** |
| exact count, all | 0.100 | 0.220 | **0.533** |
| exact count, 1–6 | 0.097 | 0.250 | **0.778** |
| counting MAE / RMSE / bias | 19.2 / 38.7 / −19.2 | 12.7 / 30.7 / −11.8 | **11.0 / 29.7 / −10.7** |
| false positives / missed | 297 / 3180 | 158 / 1927 | **57 / 1659** |
| duplicates | 1 | 0 | 0 |
| zero-detection failures (images with birds) | 30/142 | 7/142 | **1/142** |
| over-limit recognised (>6 birds → >6) | 0.686 | 0.914 | **1.000** |
| false over-limit alarm on 1–6 | 0.000 | 0.139 | 0.028 |
| empty frames with a detection | 0/8 | 1/8 | 1/8 |
| median / p95 latency (ms, 1 thread) | 144 / 228 | 151 / 248 | 157 / **444** (median ratio vs original 1.09) |
| peak RSS (test run) | 99 MB | 128 MB | 101.5 MB (+2.3 MB) |
| file size | 11.67 MB | 11.67 MB | 11.67 MB |

At production defaults 0.5/0.5 GEL V2 is the same within noise (P 0.983, R 0.601, F1 0.746, exact 1–6 0.792).
Camera-day cluster bootstrap (103 clusters, 95 %): V2−V1 ΔF1 +0.041…+0.092, Δrecall +0.039…+0.102, Δexact 1–6 +0.39…+0.65; V2−original ΔF1 +0.33…+0.44.
Correlated frames are not independent evidence; the intervals above resample camera-days.

**PIO held-out test (427 images, fixed 0.35/0.5, never tuned):** original P 0.475 / R 0.027 / F1 0.051 / exact 0.093; PIO V1 0.941 / 0.792 / 0.860 / 0.574; **GEL V2 0.944 / 0.791 / 0.861 / 0.564**.
V2 neither gains nor loses materially in the PIO domain.

## 9. By group size (GEL test, frozen thresholds; n per bucket = 8 / 12 each / 70)

| birds | n | exact: orig / V1 / **V2** | undercount: orig / V1 / **V2** | overcount: orig / V1 / **V2** | missed per image: orig / V1 / **V2** | FP per image: orig / V1 / **V2** |
|---|---|---|---|---|---|---|
| 0 | 8 | 1.00 / 0.88 / 0.88 | – | 0 / .12 / .12 | – | 0 / .12 / .12 |
| 1 | 12 | .25 / .42 / **.75** | .75 / .17 / .08 | 0 / .42 / .17 | .92 / .33 / .08 | .17 / 1.33 / .17 |
| 2 | 12 | .17 / .33 / **.92** | .75 / .25 / 0 | .08 / .42 / .08 | 1.17 / .58 / 0 | .17 / 1.17 / .17 |
| 3 | 12 | .08 / .33 / **.92** | .92 / .42 / 0 | 0 / .25 / .08 | 2.17 / 1.25 / 0 | .25 / 1.17 / .08 |
| 4 | 12 | .08 / .25 / **.75** | .92 / .50 / .17 | 0 / .25 / .08 | 2.75 / 1.25 / .33 | 0 / 1.50 / .17 |
| 5 | 12 | 0 / .08 / **.67** | 1.0 / .50 / .25 | 0 / .42 / .08 | 3.67 / 1.33 / .25 | .17 / 1.33 / .08 |
| 6 | 12 | 0 / .08 / **.67** | 1.0 / .67 / .17 | 0 / .25 / .17 | 4.58 / 2.75 / .33 | .25 / 1.00 / .75 |
| >6 | 70 | 0 / .11 / **.24** | 1.0 / .87 / .67 | 0 / .01 / .09 | 42.8 / 26.2 / 23.5 | 4.1 / 0.96 / 0.56 |

Per-bucket n is 8–12, so each cell is indicative only (the table is in `analysis_tables.md` with recall/precision per bucket and the dev equivalents). **Does V2 detect more birds in five- and six-bird groups? Yes, on overhead GEL**
(missed 0.25 and 0.33 per image vs 1.33 and 2.75 for V1). It still miscounts a third of them; the 95 % development target is **not** met (best group exact 0.92 at n=12).
Nothing is capped at six: the 7+ column is counted by the detector, bounded only by the application's existing 50-box cap.

## 10. Where chickens disappear (missed-chicken investigation)

Stage inventory of the existing pipeline, from code (`scan_cv/config.py`, `detector.py`, `object_validation.py`, `frontend/.../liveConfig.js`): (1) raw network boxes → (2) post-processing:
confidence 0.5, NMS 0.5, min box side 3 %, aspect 0.25–4, **containment suppression 0.85**, **50-box cap** (frontend live: 20 boxes, 2 confirming hits) → (3) bounded tiled recovery (auto, ≥1600 px photos) →
(4) object validation / duplicate IoU 0.85 → (5) assessment eligibility (a bird under 64 px is counted but not measured) → (6) persistence.
Measured for stages 1→2 on the GEL benchmark (no new inference; `filter_loss.json`), conf 0.5, test:

| | raw TP | TP after app filters | removed | in images with >50 raw boxes |
|---|---|---|---|---|
| original | 783 | 753 | 30 | 17 |
| PIO V1 | 3538 | 2178 | 1360 | 1345 |
| GEL V2 | 3961 / 4186 (94.6 %) | 2516 | 1445 | 1431 |

* For **1–6-bird images** the application filters remove 2 of 238 correct V2 boxes (raw recall 0.944, production 0.937, precision 0.967, exact 0.792 at 0.5/0.5). Post-processing is **not** why 1–6 birds are missed.
* The recall figure under the frozen rule is mostly the 50-box cap on crowded barn images (29 test images with >50 boxes); it says little about PoultryScan's 1–6-bird task. The rule was frozen with that metric and is not altered.
* For the original detector the loss is at stage 1: it simply does not detect most overhead birds (18 % of 1–6-bird ground truth).
* **Not measurable here:** stages 3–6 (validator rejections, stable IDs, eligibility, persistence). Those need the original failed photograph and provider mocks. No chicken's identity should be removed because weight is unavailable;
  that rule is enforced by existing code/tests which were not changed (1,234 backend tests pass).
* **The six-chicken photo is not in the repository** (screenshots lack the pixels). No replacement was invented. Drop it into `docs/gel_v2/failed_scan_photos/` (instructions in its README).

## 11. Overlapping birds / NMS (dev only)

GEL V2, conf 0.35: NMS 0.45 and 0.5 give identical results (P 0.985, R 0.562, F1 0.715, exact 5–6-bird 0.80, 0 duplicates); 0.6 adds 1 duplicate and 0.7 adds 3 with no recall gain. Higher NMS does not rescue neighbouring birds here — keep ≤ 0.5.
Overlap-heavy cases are in `visual_errors/` (five/six-bird frames, seeded-random and rule-selected best/worst frames; images are git-ignored).

## 12. Equipment false positives — **not evaluated**

No human-verified equipment negatives (blue containers, buckets, stands, feeders, water lines) exist. The only evidence: GEL empty-label frames, V2 fires on 1/8 test and 1/8 validation empties — on the test frame it is a camera
timestamp overlay ("49") on a dark night image, not equipment. The empty-frame score must not be read as equipment rejection. On the local photos V2's spurious boxes landed on feet/legs/grass (see 13).

## 13. Smartphone / real-application photographs — **no independently annotated data**

Qualitative only (`local_scan_photo_survey.json`, `local_photo_sheets/`): 454 photo files stored by the application (357 uploads, 90 debug uploads, 7 farm images; per docs/V2_FINAL_STRATEGY.md these are about 10 repeated stock/marketplace-style scenes plus tiles of them, 308 unique files, NOT 454 independent farm photographs), mostly side-view / close-up, unlabelled,
production defaults. Birds found per model: original 832, PIO V1 396, GEL V2 406. Photos with no bird: original 187, V1 214, **V2 303**. V2 < original in 189 photos, V2 > original in 55.
A random sample of 12 + 12 viewed by eye: where only the original detects, it is usually a correct whole-bird box on an obvious hen that V2 misses; where V2 finds more, the extra boxes are mostly feet/legs or blurred grass.
These counts are **not** accuracy figures (no ground truth; the original has false positives of its own). They give no support to any smartphone benefit and point to a regression. Elevated-angle photographs: none available.

## 14. Threshold optimisation

Dev sweep (4 NMS × 4 confidence): GEL V2 frozen at conf 0.35 / NMS 0.45 vs production 0.5/0.5 differ by ≤0.002 F1 on dev and test; the simpler production defaults are as good. No threshold change is recommended.
Min-box-size, 50-box cap, containment suppression and frame-edge handling were **not** swept (evaluating them needs labelled application-domain images); they are unchanged.

## 15. Recovery / candidate-assisted strategies (A–E)

A (original), B (PIO V1), C (GEL V2) are measured above. D (original + existing bounded tiled recovery) and E (original + gated V2 recovery) were **not run**: the benchmark images are 1280 px (the tiling
trigger is ≥ 1600 px) and there is no labelled application-domain set on which a gate could be tuned without tuning on test. Complementarity on GEL test (frozen): of 4,186 birds, both original and V2 match 908,
only V2 1,619, only the original **98** — overhead only, so it says nothing about side-view. Given the local-photo regression, V2 is not a useful recovery detector for the application's photographs; **Decision C is not supported**.

## 16. Frontend compatibility

The browser decodes `(1,5,N)` rows `cx,cy,w,h,score`; V2's output `(1,5,8400)` is the same contract. The app's own `yolo.js` was run **unmodified** under Node on real ONNX outputs from all three models for 21 images:
box counts identical to the backend path on 21/21 for each model. **This is a decoder simulation, not a browser test.** Real ONNX Runtime Web / Web Worker / camera / portrait-landscape behaviour was **not tested**:
the Chrome extension was not connected. The frontend loads its own copy of the model (`public/models/chicken_counter.onnx`, same hash as the backend's today) via `VITE_LIVE_MODEL_URL`; the backend and frontend must never be switched independently.
Frontend: 122/122 node tests pass, lint 0 errors (pre-existing warnings), production build succeeds.

## 17. Backend compatibility

Selection already exists and is inactive by default: `CHICKEN_DETECTOR_MODEL=candidate` + `CHICKEN_DETECTOR_CANDIDATE_PATH=models/candidates/poultryscan_gel_yolo_v2.onnx`; unset it to roll back. A missing or truncated candidate falls back to legacy
*with a reported reason* (tested); the evaluator treats any fallback as fatal. The sidecar `poultryscan_gel_yolo_v2_metadata.json` is read for the version string (`gel-v2-experimental`). No production variable was touched.

## 18. Assessment pipeline

Not changed. The detector's box interface is identical, so crop extraction, stable IDs, weight/fat/oil regression and health screening are structurally unaffected, but an end-to-end run of
GEL V2 through assessment and persistence was **not** performed (it would need provider mocks or quota; `scripts/trace_group_assessment.py` belongs to the assessment-pipeline work). Not claimed: any weight/oil improvement.

## 19. Resources

CPU ONNX Runtime, 1 thread, same machine: size 11.67 MB for all three; first call (load + inference) 445–704 ms; warm median 203–279 ms; process RSS ≈ 80 MB for each model (stand-alone detector; whole-application memory not measured);
test-run peak RSS 101 vs 99 MB (original) and 128 MB (PIO V1); median latency ratio vs original 1.09 (guard ≤ 1.25). These ran concurrently with test suites, so latency figures are noisy (GEL V2's test p95 of 444 ms was 260 ms on the dev run with the same model; the frozen guard uses the median). Resource guards pass. No PyTorch needed in production.

## 20. Licensing

GEL: CC BY 4.0, *self-declared on Roboflow Universe*, attribution to HAFL, unverified. PIO: CC BY 4.0 (Zenodo 10.5281/zenodo.16686320). Ultralytics YOLOv8 code and COCO-pretrained weights: **AGPL-3.0** unless an enterprise licence is obtained —
unresolved and relevant to any distribution of the weights or a hosted service. No local photographs were used for training. Nothing was published.

## 21. Automated tests

Backend `pytest tests`: **1,234 passed, 0 failed** (includes 30 GEL/V2 tool tests and 9 new `test_gel_v2_candidate_artifacts.py` tests: checksum manifest, metadata honesty, distinct from legacy/PIO, inactive by default, identification,
missing file, truncated file, real detect path with 0 / 1–6 / >6 birds, rollback). Frontend 122/122, build OK. New regression test for the evaluator bug in section 7. Pre-existing failures: none observed.
Not covered by new tests: stable-ID association, crop extraction, assessment isolation, scan persistence, quota behaviour — existing tests for these pass unchanged; no new V2-specific variants were written.

## 22. Target check (development targets, not guarantees)

GEL V2 on GEL overhead, 1–6-bird images, production defaults: precision 96.7 % (met, one domain), recall 93.7 % (not met), exact count 79.2 % (not met). Across the whole benchmark precision 97.8 % but recall 60 % (cap-limited).
No smartphone number exists. None of the three 95 % targets is demonstrated for PoultryScan.

## 23. Files

New: `scripts/analyze_gel_v2.py`, `analyze_gel_v2_filters.py`, `survey_local_scan_photos.py`, `tests/test_gel_v2_candidate_artifacts.py`, `docs/GEL_V2_MODEL_EVALUATION.md`, `docs/gel_v2/evaluation/*` (dumps, verdict, analysis, summary, parity, filter loss, survey, sheets),
`docs/gel_v2/failed_scan_photos/README.md`. Modified: `scripts/evaluate_gel_v2.py` (validation-acceptance clause), `tests/test_gel_v2_tools.py`. Extracted by you (untracked, plus 3 tracked PIO files overwritten): `models/candidates/*`.
Scratch (outside the repo): parity image set and the browser/decoder harness in the session scratchpad.

## 24. Remaining blockers

1. Verified smartphone / side-view photographs with human annotations (the decisive gap).
2. Human-verified equipment hard negatives.
3. The original failed six-chicken photograph.
4. A fresh, group-disjoint independent test set.
5. AGPL / enterprise-licence decision.
6. A real-browser ORT-Web run if V2 is ever reconsidered.

## 25. Recommendation

Keep the original detector in production. Do not activate GEL V2 or PIO V1. Do not retrain on this data alone: a model trained only on overhead imagery has now failed to transfer twice (PIO V1, GEL V2).
If the frozen rule is judged too harsh for its recall metric (it is dominated by 50-box-capped crowded scenes), the correct route is a new dated `selection_rule_v2.yaml` — but any approval it produced would be post-hoc, so it would require
fresh test data first. The safest next step is collecting a few hundred annotated smartphone photographs of 1–6 chickens (side, 45°, top-down) with equipment in frame, then training with those mixed in.

## 26. Answers to the developer questions

* **Epochs completed?** 50 of 50. **Best checkpoint?** `last.pt` (epoch 50) by the pre-registered score.
* **Better than the original?** On overhead GEL and PIO, yes by a wide margin. On the application's own stored photographs, apparently not (unlabelled, qualitative).
* **Better than PIO V1?** On overhead GEL yes (partly in-domain); on PIO equal; on application photos no better.
* **Recall improvement?** GEL test +0.064 over V1 (95 % CI +0.04…+0.10) and +0.364 over the original; PIO test +0.000 vs V1.
* **Exact-count improvement?** GEL test 1–6: +0.53 vs V1, +0.68 vs original; PIO test −0.01 vs V1.
* **Five/six-bird groups?** More detected on GEL overhead (67 % exact vs 8 %), unproven elsewhere.
* **More equipment false positives?** Unknown — no equipment data; feet/leg false positives seen on side-view photos.
* **Helps recover original's misses?** Not shown; on overhead GEL the original finds only 98 birds V2 misses.
* **Works with the live-camera pipeline?** Decoder-compatible (Node simulation); real browser untested.
* **Preserves weight/fat/oil/health?** Interface unchanged, tests pass; end-to-end unverified.
* **Light enough?** Yes: 11.67 MB, same latency/memory class as the original.
* **More training needed?** No — the curve has plateaued. **More smartphone data?** Yes, essential.
* **Safest next step?** Keep the original; collect annotated smartphone/equipment photos (section 25).

## Correction (2026-12-16)

Earlier text called the 454 local files "real photographs" / "real farm photos". They are mostly repeated stock-style scenes and tiles of them (docs/V2_FINAL_STRATEGY.md), so they carry much less evidential weight than 454 independent photos. The direction of the finding (GEL V2 does not help on side-view photos) is unchanged and is supported independently by docs/PIO_MODEL_EVALUATION.md and the overhead-only training data, but it must be read as a weak, qualitative signal, not a measurement. The REJECTED verdict does not depend on these files: it follows from the frozen validation criteria.
