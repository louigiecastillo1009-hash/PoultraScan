# GEL cross-domain benchmark: original detector vs PIO V1

**Scope.** Both detectors scored on identical GEL overhead-barn images. This measures *cross-overhead-domain* behaviour only. It says nothing reliable about smartphone side-view photographs. No model was trained, activated, or replaced; no AI API was called.

All numbers come from `benchmark_results.json/.csv` produced by `scripts/evaluate_gel_models.py` (new, isolated; reuses `scan_cv.detector.detect`, `scripts/pio_metrics.py`).

## Reproduce (from `backend/`)
```
python scripts/evaluate_gel_models.py manifest
python scripts/evaluate_gel_models.py run --role dev  --detector legacy    --label original
python scripts/evaluate_gel_models.py run --role dev  --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --label pio_v1
python scripts/evaluate_gel_models.py freeze            # dev only; writes frozen_config.json
python scripts/evaluate_gel_models.py run --role test --detector legacy    --label original
python scripts/evaluate_gel_models.py run --role test --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --label pio_v1
python scripts/evaluate_gel_models.py report
```
The test run refuses to start without `frozen_config.json` and checks that it was made for the same model hash. A candidate that falls back to the legacy detector aborts the run (exit 3).

## Models (verified)
| | Original | PIO V1 |
|---|---|---|
| File | `models/chicken_counter.onnx` | `models/candidates/poultryscan_pio_yolo_v1.onnx` |
| SHA-256 | `907f7cf0e7f7dcf5…1502cd4` | `69fb8f880b060442…a1705` (matches `PIO_MODEL_EVALUATION.md`) |
| Size | 11.67 MB | 11.67 MB |
| Input / output | 640x640, `(1,5,8400)`, class index 0 | same contract |
| Active mode reported by loader | `legacy` | `candidate` (no fallback) |

Production settings used: confidence 0.5, NMS IoU 0.5, min box side 3 % of the short image side, aspect 0.25-4, containment 0.85, **max 50 detections**, 1 ONNX thread. "Raw" mode switches the size/aspect/containment filters and the 50-box cap off (max 3000) to measure the network itself. Dumps keep boxes down to confidence 0.03, so mAP curves start there. Matching: greedy one-to-one, IoU >= 0.5, highest confidence first; unmatched prediction overlapping an already matched bird = duplicate. mAP is 101-point COCO-style.

## Evaluation data (leakage-resistant)
* Pool = all 2,598 GEL images (official splits kept only as `orig_split` provenance and **not** used). Related images are linked into components by camera-day, exact hash and dHash near-duplicate (Hamming <= 6): 408 camera-days -> 383 components (largest 190 images).
* Components were split 50/50 into dev and test pools; at most 2 images per camera-day; stratified by chicken count. **Dev 120 images (92 camera-days), test 150 images (103 camera-days); 0 shared components or camera-days.** Manifest sha256 `4eae15c6…`.
* Test: 8 empty-label, 12 each of 1-6 chickens (72 natural 1-6 scenes), 70 scenes with more than 6. 4,186 labelled chickens.
* The sample deliberately over-represents 1-6 chicken scenes (48 % vs about 22 % of GEL), so pooled numbers are **not** the natural GEL distribution. Per-count tables are the comparable view.
* Scenes with 1-6 birds occur naturally, so derived crops were not needed or made. Full-scene results only.

## Threshold tuning (dev only, then frozen)
Grid confidence {0.25, 0.35, 0.5, 0.6} x NMS {0.45, 0.5, 0.6, 0.7}, rule: max F1 in production mode on dev. Selected: original conf 0.25 / NMS 0.45; PIO V1 conf 0.35 / NMS 0.45. **Thresholds barely matter**: V1 dev F1 ranges 0.651-0.667 across the whole grid; the limiting factors are the 50-box cap and small/overlapping birds. Production thresholds were not changed.

## Main result: test pool, 150 images, production defaults (conf 0.5, NMS 0.5)
| Metric | Original YOLO | PIO V1 |
|---|---|---|
| Precision | 0.791 | **0.960** |
| Recall | 0.180 | **0.520** |
| F1 | 0.293 | **0.675** |
| mAP50 (production mode) | 0.252 | **0.552** |
| mAP50-95 | 0.136 | **0.365** |
| True / false positives | 753 / 196 | 2,178 / 91 |
| Missed chickens | 3,433 | 2,008 |
| Duplicates | 3 | 0 |
| Exact count accuracy (all 150) | 8.7 % | 17.3 % |
| Counting MAE / bias | 21.6 / -21.6 | 13.1 / -12.8 |
| ">6 chickens" detected (70 crowded) | 58.6 % | **88.6 %** |
| False ">6" alarm on 1-6 scenes | 0 % | 2.8 % (2 of 72) |
| Median / P95 latency (detect() only, 1 thread) | 144 / 228 ms | 151 / 248 ms |
| Peak process RSS (test run) | 99 MB | 128 MB |
| Model file | 11.67 MB | 11.67 MB |

Raw network output (no filters, no 50-box cap), same conf 0.5:
| | Original | PIO V1 |
|---|---|---|
| Precision / recall / F1 | 0.795 / 0.187 / 0.303 | 0.734 / **0.845** / **0.786** |
| mAP50 / mAP50-95 | 0.309 / 0.163 | **0.850 / 0.540** |
| FP / missed | 198 / 3,400 | 1,280 / 648 |
| Count MAE / bias | 21.3 / -21.3 | 9.6 / +4.2 |
| ">6" detected / false ">6" on 1-6 scenes | 58.6 % / 0 % | 94.3 % / **33 %** |
| P95 latency | 230 ms | 465 ms |

Frozen "selected" configuration (test): original F1 0.366; V1 F1 0.684 (production). V1's false ">6" alarms on 1-6 scenes rose from 2.8 % to **13.9 %**, so the dev-F1-selected setting is *worse* for the application and is not recommended. Defaults stay.

### Natural 1-6 scenes only (72 images, production defaults)
| | Original | PIO V1 |
|---|---|---|
| Precision / recall / F1 | 0.94 / 0.18 / 0.31 | 0.78 / 0.54 / 0.64 |
| Exact count accuracy | 6.9 % | 22.2 % |
| MAE / bias | 2.82 / -2.82 | 1.65 / -1.10 |
| Exact by true count 1 / 2 / 3 / 4 / 5 / 6 | 17 / 17 / 8 / 0 / 0 / 0 % | 42 / 25 / 25 / 17 / 17 / 8 % |

(12 images per count; each percentage is out of 12, so the intervals are very wide.)

## Failure analysis (test, conf 0.5)
Quantified with `failure_categories` in the script; categories overlap.
| | Original (raw) | PIO V1 (raw) | PIO V1 (production) |
|---|---|---|---|
| Missed chickens | 3,403 | 648 | 2,008 |
| ...overlapping another labelled bird | 2,886 (85 %) | 458 (71 %) | 1,705 (85 %) |
| ...in a dense neighbourhood (>= 3 birds within 1.5 box widths) | 2,543 | 336 | 1,521 |
| ...small (< 5 % of frame side) | 189 | 83 | 173 |
| ...touching the image border | 295 | 91 | 244 |
| ...isolated, not small, not on border | 360 | 135 | 187 |
| False positives | 198 | 1,279 | 91 |
| ...tiny (< 3 % of frame side) | 0 | 918 | 0 (removed by the min-size filter) |
| ...no labelled bird nearby | 10 | 1,131 | 58 |

Findings:
1. **Production-mode V1 loses 1,360 extra birds to the 50-detection cap and size filter** (2,008 vs 648 missed). The cap does not affect the ">6" decision but dominates counts on crowded scenes.
2. **The original detector misses even isolated, full-size birds** (360), e.g. a single 60 px white bird on litter, so GEL exposes a real recall weakness on overhead views. That weakness is expected for a detector not trained on overhead imagery and is not evidence about side views.
3. **V1 false positives**, from the images viewed (`visual_errors/`): litter/scratch patches in sparse scenes, and one large box on a concrete slab (equipment-like). V1's 1,131 "no GT nearby" raw FPs are mostly tiny litter boxes; in dense flocks some may be real birds GEL left unlabelled (the GEL audit notes missed birds in clusters), so raw precision is a lower bound. I did not manually adjudicate them.
4. Feeders, drinkers and buckets: not observed in the sampled images beyond the slab. No claim about them.
5. Equipment FPs per category (feeder/drinker/etc.) were not individually quantified: unavailable evidence.

Visual comparisons (git-ignored images in `visual_errors/`, index in `visual_errors/index.json`): 3 original-better, 3 V1-better, 2 both-succeed, 3 both-fail, 2 empty-label frames, 4 seeded-random frames. The "original better" cases are single-bird/few-bird scenes where V1 adds litter FPs.

## Cross-domain reading
| Domain | Evidence | Reading |
|---|---|---|
| PIO overhead, held-out crops | V1: exact 57.8 %, F1 0.86 (`PIO_MODEL_EVALUATION.md`) | in-domain |
| GEL overhead, different farm/cameras | V1 raw recall 0.85, production F1 0.68; exact 22 % on natural 1-6 scenes | **V1 transfers across overhead datasets, but much worse than in-domain**; it still beats the original by a wide margin on recall |
| Smartphone side view | V1 failed (previous evaluation); GEL cannot test this | unmeasured here |

These metrics are not directly comparable: PIO numbers are mostly on crops with at most 6 birds, GEL numbers on full 1280x1280 scenes with a median of ~20 birds. Do not read 0.86 vs 0.68 as a pure transfer penalty.

## GEL suitability answers
* *Does GEL expose weaknesses in the original detector?* Yes: recall 0.18 on overhead birds, including isolated ones.
* *Does V1 generalise to GEL?* Partly: strong recall and a clear gain over the original, but weaker precision/counting than on PIO and sensitive to litter texture.
* *Which is better on GEL?* V1 on every detection metric; the original only wins on some few-bird scenes by avoiding litter FPs.
* *Meaningful new visual diversity?* Yes for the overhead family: different barn, litter, lighting, camera heights, sparse early-stage and empty pens, small birds.
* *Useful equipment examples?* Limited: fixed slab/mat/wall equipment and litter that V1 misfires on; no feeders/drinkers/buckets confirmed.
* *Supports 1-6 counting evaluation?* Yes, with natural 1-6 scenes (about 22 % of GEL), overhead only.
* *Supplementary training value?* Plausible as a small share (sparse scenes, litter hard negatives, small birds), **unproven**: no training experiment was run.
* *Addresses the smartphone side-view problem?* **No.**

## Limitations
150 test images from 93 components; confidence intervals not computed (images in the same barn are correlated). Latency/RSS are one laptop, one thread, one run. GT in dense clusters is imperfect. GEL empty-label frames are not human-verified negatives. Peak RSS is whole-process.

## Runtime of this benchmark
Dev runs 195 s (original) and 216 s (V1); test runs 98 s and 122 s on the developer's Windows CPU (all 2 NMS x 2 modes per image for test, 4 NMS x 2 modes for dev). No GPU.
