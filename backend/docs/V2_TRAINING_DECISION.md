# V2 training decision (2026-12-15)

## Decision: **C. Additional data required before training** (with GEL kept as a small supplementary/evaluation source)

Evidence (details: `gel/model_comparison/GEL_MODEL_COMPARISON.md`):
* PIO V1, trained only on PIO, already beats the original detector on GEL (test F1 0.675 vs 0.293 in production mode; raw recall 0.85 vs 0.19). So GEL's *marginal* value over PIO for overhead detection is not demonstrated; V1 already generalises across overhead datasets, with a drop from in-domain (exact count 22 % on natural 1-6 GEL scenes vs 58 % on PIO crops; not directly comparable).
* What GEL adds that V1 lacks: sparse/early-stage scenes with litter and fixed equipment where V1 produces false positives (tiny litter boxes, one large box on a concrete slab), and small-bird/crowd variety. These could help as capped hard-negative/diversity data, but that is a hypothesis; no GEL-assisted training has been run.
* GEL cannot touch the real blocker: V1 failed on side-view photographs, and no verified side-view training set or human-verified smartphone benchmark exists (`debug_uploads` are stock images; usable count 0).
* Not Decision D: the original detector recalls only 18 % of overhead birds, and V1 was rejected for side views, so detector quality for the product domain is still unproven, not "sufficient". Not A: there is no target-domain data to mix with.

GEL role: **retain for evaluation; include in a later pilot only as a capped minority supplementary domain** (sparse/empty scenes and small birds, <= ~10-15 % of images), never as the main source. Group-split by camera-day/near-duplicate component (the V2 preparer already does this); drop the 3 malformed label files.

## Approval-gate status (brief section 28)
| # | Gate | Status |
|---|---|---|
| 1 | GEL evaluated against existing models | **Done** (150 test / 120 dev images) |
| 2 | Cross-domain weaknesses documented | **Done** (overhead only) |
| 3 | Suitable side-view data identified and prepared | Identified (see `V2_SIDE_VIEW_DATASET_RESEARCH.md`); **not prepared** |
| 4 | Training annotations verified | **Not met** |
| 5 | Leakage addressed | Done for GEL/PIO (group splits); not applicable until side-view data exists |
| 6 | Independent smartphone evaluation set | **Not met** (tooling ready: `scripts/smartphone_benchmark.py`) |
| 7 | Licensing reviewed | Partial: GEL CC BY 4.0 (self-declared, unverified); PIO per its audit; Cobb conflict open; Dense-Chicken unstated; Big Broiler AGPL-3.0; Ultralytics AGPL-3.0 open |
| 8 | Mixture justified | Provisional only (below) |
| 9 | Notebook reproducible | Existing `training/pio_v2/train_poultryscan_mixed_v2.ipynb` has smoke, pilot, early stopping, ONNX export, snapshot/resume (verified in `PIO_V2_READINESS.md` by a CPU smoke and an interrupted-resume test). I did **not** modify it this session |
| 10 | Pilot acceptance criteria declared | Proposed below; needs your sign-off before any run |

**No training was executed, no GPU used, no model activated.**

## Provisional mixture (hypothetical starting point, to be rebalanced to real data)
Illustrative brief ratios: 35 % public side-view, 20 % own smartphone, 20 % GEL, 10 % PIO, 15 % hard negatives. I recommend **lowering GEL to <= 10 %** and PIO to ~10 %, because both are overhead and V1 shows an overhead-heavy mix fails on side views; raise own smartphone + side-view public data to >= 50 % of images; hard negatives (verified empty or fully labelled scenes, incl. GEL empty pens, buckets, blue containers, stands, feeders) ~15 %. Cap per acquisition group. Final ratios depend on what is actually annotated.

## Starting checkpoint (controlled pilot, when gates pass)
| Init | Facts | Risk |
|---|---|---|
| COCO `yolov8n.pt` | V1 was trained from it; AGPL-3.0 | Needs more data; no chicken prior |
| `models/chicken_counter.pt` | Existing production weights (provenance in repo; `.pt` available; used as the notebook's smoke start) | Carries its own domain bias; licence follows Ultralytics |
| `poultryscan_pio_yolo_v1.pt` | COCO -> PIO; stripped checkpoint (not resumable, usable for fine-tuning) | Strongest overhead bias; likely worst for side views |
Pilot: identical data, seed, 5-10 epochs, imgsz 640, batch ~16, AMP, early stopping; three inits compared on the **human-verified smartphone validation split**; do not assume V1 is best. No ONNX-to-PyTorch conversion.

## Proposed pilot acceptance criteria (declare before running; adjust with you)
On the verified smartphone test split, versus the production detector: recall and exact-count accuracy for 1-6 birds higher by a margin set in advance (suggest >= +10 points), precision not lower, **false ">6" alarms <= 1 %**, zero detections on the verified hard-negative set above a stated tolerance, no regression on overhead sets beyond a stated bound, same ONNX contract, median CPU latency within ~20 % of the current model, still ~12 MB. Full training only if the pilot passes without regression. Thresholds are never tuned on the test split.

## Hard negatives and smartphone benchmark workflow (plan; nothing run)
1. Collect with `scripts/collect_hard_negatives.py collect --images DIR --out research_local/hard_negatives` on authorised photos; a person sets `chicken | not_chicken | unsure` plus category (bucket, blue_container, stand, feeder, drinker, bag, tool, empty_pen). Detector/validator suggestions are never labels.
2. Photos verified to contain zero chickens get empty YOLO label files; photos with chickens plus equipment must label every chicken; a photo with any unlabelled chicken is never a negative.
3. Benchmark: `scripts/smartphone_benchmark.py init -> propose -> (human CVAT/Label Studio) -> finalize -> audit`; split by acquisition group before labelling. Target coverage: 0, 1-6 and >6 chickens, equipment, occlusion, angles, lighting, distances. The evaluator refuses unverified images.
4. Blocker: none of this data exists yet; it needs your farm photos and annotation time. Do not fabricate labels.

## Licensing and privacy notes
Ultralytics YOLOv8 code/weights and any fine-tuned weights are AGPL-3.0 unless an enterprise licence is obtained: unresolved (`RELEASE_RENDER_AND_LICENSES.md`). GEL: CC BY 4.0 as declared in its README (attribution to HAFL, Switzerland via Roboflow Universe), not independently verified. Keep farm photos private; no upload anywhere was done.

## Files
Created: `scripts/evaluate_gel_models.py`, `docs/gel/model_comparison/{GEL_MODEL_COMPARISON.md, benchmark_results.json/.csv, eval_manifest.csv, eval_manifest_info.json, frozen_config.json, dumps/, visual_errors/}`, `docs/V2_SIDE_VIEW_DATASET_RESEARCH.md`, this file. No existing file modified; raw GEL/PIO untouched; no tests were added for the new script (validated by running it end to end).

## Next actions
1. Collect and label your own smartphone photos (priority).
2. Count/inspect Open Images `Chicken`; email the Cobb authors.
3. Decide Ultralytics licensing route.
4. Sign off pilot criteria; then a 5-10 epoch pilot with a GEL share <= 10 %.
