# PIO detector evaluation: existing detector vs `poultryscan_pio_yolo_v1`

**Decision: REJECTED as a replacement for the existing detector (not activated). It is a large improvement on PIO-style overhead imagery, but it fails on side-view chickens, which is the product's domain, and it misses every 95 % development target. Details and evidence below. Nothing here is a smartphone-validated result.**

Every number comes from files in `docs/pio/` produced by scripts in `scripts/`; nothing was typed in by hand. The application's own `scan_cv.detector.detect` (OpenCV letterbox, ONNX Runtime CPU, 1 thread, NMS, production filters) is used for both models and scored with `scripts/pio_metrics.py` (unit-tested).

## 1. Artifact verification (Phase 1)
| Check | Result |
|---|---|
| Files | all 7 present: `.onnx`, `.pt`, `_last_resumable.pt`, `_metadata.json`, `results.csv`, `args.yaml`, `preparation_report.json` |
| SHA-256 vs metadata | match for `.onnx` (`69fb8f88…`), `.pt` (`0a0f84a5…`), `_last_resumable.pt` (`92beb1ec…`) |
| Full run, not smoke | metadata `run_mode: full`; `results.csv` has 50 epochs; `args.yaml` epochs 50, patience 15, batch 16, imgsz 640, Tesla T4, 2,476 s |
| Architecture / provenance | YOLOv8n (Ultralytics 8.4.87, AGPL-3.0), fine-tuned from the **COCO** `yolov8n.pt`, **not** from the existing `chicken_counter.pt` |
| ONNX contract | opset 17, FP32, input `images (1,3,640,640)`, output `output0 (1,5,8400)`, no embedded NMS: the same contract the application and browser already decode |
| Class | one class, id 0; its name in the checkpoint is `item` (the data file named it so), not `chicken`. Harmless because the app reads class index 0 |
| Dataset used | prepared PIO: 2,001 train / 427 val / 427 test images (originals + crops); manifest sha256 `2eef1e7b…` |
| `_last_resumable.pt` | **cannot resume training**: both `.pt` files are stripped (epoch -1, no optimizer state). Keep them for inference/fine-tuning, not for `resume=True` |
| Early stopping | did not trigger; best epoch = 50 (metrics still creeping up) |

Tests pinning this: `tests/test_candidate_artifacts.py` (hash, contract, loading via the switch, rollback).

## 2. Training analysis (Phase 2)
Chart: `docs/pio/figures/training_curves.png` (regenerate: `python scripts/plot_training_curves.py`). Recorded values, final epoch on the prepared **val** split (crops + crowded originals, Ultralytics validator): precision 0.944, recall 0.650, mAP50 0.658, mAP50-95 0.444.
- Train and validation losses fall together all 50 epochs (box 1.03 / 1.15, cls 0.47 / 0.54, dfl 0.887 / 0.952): a modest generalisation gap, **no divergence, no overfitting signal**; mAP50-95 is still rising at epoch 50, so mildly under-trained.
- Recall sits at about 0.65 from epoch ~10 while losses keep falling. Consistent with a ceiling from `max_det=300` against crowded images (median 211 chickens, up to 1,151 per frame), which the app-side evaluation below supports (uncapped recall 0.80); not proven.
- The Ultralytics val numbers mix crowded originals with crops and use its own thresholds, so they are **not** counting accuracy and not comparable with section 4.

## 3. Method
* **Data:** prepared, leakage-resistant splits (`PIO_DATASET_AUDIT.md`), unchanged and not reshuffled. `val` = 204 crops + 223 crowded originals; `test` = 204 crops + 223 crowded originals. The official 2025 test images have no labels and were not used for any score. Independent observations: the 204 test crops come from only **56 source photographs / 41 near-duplicate groups** (val: 72 / 44), so they are far fewer independent samples than 204 and any interval over crops understates the uncertainty.
* **Thresholds:** baseline = production defaults (confidence 0.5, NMS IoU 0.5). Candidate thresholds were chosen on **val only** (section 5), then frozen in `docs/pio/frozen_candidate_config.json` before the first candidate test run.
* **Fail-loud loading:** `scripts/evaluate_pio_detector.py --detector legacy|candidate` aborts (exit 3) if the requested detector is not the one that loaded, and writes the active model path and sha256 into each report (baseline `907f7cf0…`, candidate `69fb8f88…`). Evaluating through `SCAN_DETECTOR_MODEL` is refused to avoid conflicting switches.

## 4. Results

### 4.1 One-to-six chicken crops, production behaviour (50-box cap and size filters on)
| Metric | Existing, val | Candidate, val | Existing, **test** | Candidate, **test** | Test difference |
|---|---|---|---|---|---|
| Crops / chickens | 204 / 714 | 204 / 714 | 204 / 714 | 204 / 714 | |
| Precision @0.5 | 0.545 | 0.930 | 0.602 | 0.905 | +0.303 |
| Recall @0.5 | 0.084 | 0.840 | 0.095 | 0.826 | +0.731 |
| F1 | 0.146 | 0.883 | 0.164 | 0.864 | +0.700 |
| mAP50 | 0.100 | 0.909 | 0.145 | 0.869 | +0.724 |
| mAP50-95 | 0.054 | 0.614 | 0.072 | 0.571 | +0.499 |
| Exact count accuracy | 6.9 % | 58.8 % | 4.9 % | **57.8 %** | +52.9 points |
| Counting MAE | 2.99 | 0.57 | 2.97 | 0.68 | -2.29 |
| Counting bias | -2.96 | -0.34 | -2.95 | -0.30 | |
| Missed chickens | 654 | 114 | 646 | 124 | -522 |
| Duplicate detections | 0 | 0 | 0 | 0 | 0 |
| False positives | 50 | 45 | 45 | 62 | +17 |
| False "more than 6" on these 1-6 crops | 0 % | 1.0 % | 0 % | 2.5 % | +2.5 points |

Exact count on test crops, Wilson 95 % interval (treating crops as independent, which they are not): existing 4.9 % [2.7, 8.8]; candidate 57.8 % [51.0, 64.4].

### 4.2 Exact counting by actual number of chickens (test crops, 34 per count)
| Actual count | Crops | Existing correct | Candidate correct (under / over) |
|---|---|---|---|
| 0 | 0 | not testable (crops always contain 1-6 chickens) | not testable |
| 1 | 34 | 24 % | **68 %** (2 / 9) |
| 2 | 34 | 3 % | 74 % (6 / 3) |
| 3 | 34 | 0 % | 62 % (10 / 3) |
| 4 | 34 | 3 % | 50 % (14 / 3) |
| 5 | 34 | 0 % | 53 % (12 / 4) |
| 6 | 34 | 0 % | **41 %** (16 / 4) |
| 7 or more (223 crowded originals) | 223 | detects "over 6" in 39 % | detects "over 6" in **100 %** |

Val has the same shape (candidate: 82, 68, 56, 47, 47, 53 %). The candidate **undercounts** groups of 3-6 about half the time; the existing detector is worse everywhere on this data. Even single-chicken exact accuracy is only 68 %, because the candidate also fires on neighbouring birds that the crop protocol did not label (see 4.5).

Test error distribution (found minus actual): exact 118, one short 33, two short 20, three or more short 7, one extra 21, three or more extra 5 (of 204). Worst cases: 6 actual / 0 found; 5 / 1; 5 / 1; 6 / 2; and the opposite 3 actual / 7 found and 6 actual / 10 found (these over-count cases were not inspected individually, so their cause is unconfirmed). Missed chickens are small (median box 10.5 % of the image's short side vs 18.9 % for all chickens) and 42 % touch the crop edge; 56 % of false positives touch the edge, so part of the "false positive" figure is real chickens left unlabeled by the crop protocol (chickens under 15 % visible are not labelled). Precision is therefore slightly pessimistic.

### 4.3 Crowded originals (more than 6 chickens), test
| | Existing | Candidate |
|---|---|---|
| Recall, raw network output (no 50-box cap) | 0.017 | **0.812** |
| Precision, raw | 0.493 | 0.961 |
| mAP50, raw | 0.040 | 0.912 |
| "More than 6" detected | 39.5 % | **100 %** |
| Recall in production mode (50-box cap) | 0.017 | 0.214 |

The production cap of 50 detections limits recall on crowded frames by design; it does not affect the "over 6" decision. Counting hundreds of chickens exactly is not a goal (exact accuracy 0-3 %).

### 4.4 Resources (idle machine, 1 CPU thread, fresh process, two alternating runs each; `docs/pio/resources_*_run*.json`)
| | Existing | Candidate |
|---|---|---|
| Artifact size | 12,238,769 B (11.67 MB) | 12,238,533 B (11.67 MB) |
| Cold load | 0.23-0.35 s | 0.16-0.17 s |
| RSS after load / peak | 80 / 92 MB | 80-81 / 92-93 MB |
| 1, 3, 6 chicken crop, median (p95) | 140 (154-235), 142 (153-251), 136-140 (158-170) ms | 141 (240), 138 (164-168), 137-139 (158-180) ms |
| Crowded 1920x1080 frame, median | 139-141 ms | **161-162 ms** |
Same architecture, so no practical difference except the extra NMS work on crowded frames. These are local numbers; they do not establish Render capacity.

### 4.5 Visual evidence
`scripts/visual_compare_detectors.py` writes ground truth | existing | candidate panels to `datasets/prepared/visual_comparison/` (git-ignored; PIO photographs). Selection is rule-based and seeded: 2 random crops per count 1-6, the crops where the candidate is worse than the existing detector (6 exist of 204), where both fail by 2+ (30 of 204), and 3 crowded scenes. Inspected examples: a single-chicken crop of a dense pile where the candidate's extra boxes sit on real but unlabeled birds; a 6-chicken crop where tiny birds at the edge are missed (existing finds none, candidate finds 4).

### 4.6 Outside the PIO domain: the decisive finding
`scripts/compare_detectors_unlabelled.py` ran both detectors on the 90 non-PIO files in `static/debug_uploads/` (side-view marketplace-style images). There is **no independent ground truth**, so this is a disagreement check, not an accuracy measure (`docs/pio/unlabelled_disagreement.json`).

> **Correction (2026-12-15, V2 analysis):** those 90 files are **only 10 distinct scenes** (perceptual-hash clusters of 19, 17, 16, 15, 6, 5, 5, 5, 1, 1 files; the grouping is identical at Hamming distance 6, 10 and 14). All "of 90" counts below therefore describe about 10 independent samples repeated, not 90, and no statistical weight should be put on them. They look like web/stock-style images of unknown licence rather than farmers' phone photographs. The direction of the finding (the candidate loses side-view chickens) is also supported by the controlled shrink experiment in `docs/PIO_V2_ROOT_CAUSE_ANALYSIS.md`, but it is a qualitative regression check, not a benchmark.
| | Existing | Candidate |
|---|---|---|
| Photographs with **zero** detections | 5 | **26** |
| Photographs reported as "more than 6" | 15 | **0** |
| Same count as the other detector | 16 of 90 | |
| Agrees with the 10 AI-read sample counts (not independent) | 7 of 10 | 1 of 10 |
Viewed directly, no labels needed: on a photo of five hens standing side by side the candidate finds **0** and the existing detector finds 5; on a three-hen photo its four "chickens" are boxes on the **feet**; on a pasture photo with dozens of birds it finds 4 where the existing detector finds 27, so a scan that must be refused as "too many" would be accepted. The candidate learned overhead broiler-house appearance and lost side-view chickens (it started from COCO weights and never saw side views). The existing detector is also imperfect (e.g. tall boxes covering overlapping hens) but is usable in this domain.

## 5. Threshold optimization, validation only
`scripts/tune_pio_thresholds.py` (hard-wired to `val`): NMS IoU {0.4, 0.5, 0.6, 0.7} x minimum box size {1.5 %, 3 %} x confidence {0.25 ... 0.70}. Rule written before the sweep: precision >= 0.90, "over 6" detection on crowded originals >= 99 %, at most 1 % of 1-6 crops falsely called "over 6"; then maximise exact count, then lower MAE.
- Selected by the rule: NMS 0.5, min box 0.015, confidence 0.55 (config B): val exact count 59.8 % vs 58.8 % for the defaults (config A): two images of 204.
- Higher NMS IoU adds duplicates (0.6: 2, 0.7: 5) without gain. Lower confidence helps counting (0.30: 65.7 %, recall 0.89) but violates the false over-limit constraint (2.5 %) and drops precision to 0.88, so it was **not** adopted. Per-setting numbers: `docs/pio/threshold_selection_candidate_val.json`.
- **Frozen before test** and tie-break declared in advance: B replaces A only if it is at least 2 points better on test with no more false over-limit alarms. Test: B 58.8 % vs A 57.8 % exact count (+1.0 point; B right / A wrong on 5 crops, the reverse on 3), B false over-limit 0.5 % vs 2.5 %. Tie-break not met: **no candidate-specific thresholds are needed**; B's lower false-alarm rate is noted for a second training phase.

## 6. PyTorch vs ONNX parity (Phase 7)
`scripts/verify_onnx_parity.py` (`--glob` selects crops or originals; app code path for ONNX, Ultralytics for PyTorch; conf 0.5, IoU 0.5):
| Set | Identical count | Within 1 | Boxes matched at IoU 0.5 | Mean matched IoU | Mean confidence gap |
|---|---|---|---|---|---|
| 60 val crops, candidate | 51 / 60 | 60 / 60 | 97.0 % of PyTorch boxes | 0.969 | 0.014 |
| 25 crowded originals, candidate | 7 / 25 | 13 / 25 (mean gap 2.8 boxes of ~365) | 99.6 % | 0.987 | 0.004 |
| 40 val crops, **existing** (reference) | 26 / 40 | n/a | 37 of 42 | 0.985 | 0.042 |
Residual differences are borderline boxes near the threshold caused by the app's OpenCV letterbox vs Ultralytics preprocessing. No unexplained discrepancy: classes, coordinate mapping and decoding agree, and the candidate's parity is tighter than the existing model's own. The browser decoder (`live/yolo.js`) gave the same counts as the Python path on 20 of 20 candidate raw outputs (decoder check only, not a browser run).

## 7. Smartphone-domain and camera-distance validation: PENDING
No independently labelled smartphone data exists in the repository: `scripts/detection_labels_sample.json` was labelled by an AI reading the images; `datasets/chicken_weight/` has weight labels but no chicken counts or boxes. Section 4.6 is therefore qualitative evidence only. Distance targets (1 m single; 1.5 m two to three; 2 m four to six; 3 m proposed upper limit) remain **proposed**; no photograph with a recorded distance exists, and the detector does not measure distance. Protocol to run when photographs exist: same chickens at 0.5-4 m (tape-measured), an independent person's counts, then exact accuracy, recall, false positives, box size and latency per distance with `scripts/benchmark_distance_consistency.py` / `evaluate_detection.py` (use `--detector` through the evaluator, not env overrides).

## 8. Gemini comparison: method only (no result)
Three methods on the **same** independently counted photographs: A = a standalone Gemini request (exact prompt, model version and settings recorded), B = existing PoultryScan detector + pipeline, C = a candidate detector + the same pipeline. Report exact-count accuracy, missed and false chickens, repeat-scan consistency (same photo 5 times), per-chicken association, latency, invalid outputs and prediction coverage; bound the API calls. Not run: no verified photo set and no credentials were used. No comparison figure exists.

## 9. Approval gates (existing policy)
| Gate | Result |
|---|---|
| Artifact integrity, full run | pass |
| PyTorch / ONNX parity | pass |
| Held-out PIO detection and counting vs existing | pass (large gain), but precision and exact count < 95 % |
| 1-6 exact counting >= 95 % | **fail** (57.8 %) |
| 5-6 chicken groups | **fail** (53 % and 41 %) |
| Single chicken | 68 % on PIO crops; **severe regression off-domain** |
| "Over 6" detection | pass on PIO originals (100 %); **fail off-domain** (0 of 15 flagged) |
| Smartphone-domain validation | **not available**; qualitative evidence negative |
| Resources | pass (same as existing) |
| Browser contract / downstream association | pass (same contract; tests) |
| Licensing | unresolved AGPL review |

## 10. What the evidence supports and what it does not
- Supported: fine-tuning on PIO turns a detector that finds about 8 % of chickens in overhead house imagery into one that finds about 83 %, at the same CPU cost, with parity-verified ONNX export.
- Supported: the model forgets side-view chickens, so it must not replace the existing detector.
- Not supported: any claim of better accuracy on farmers' smartphone photos, weight, fat, oil or health.
- Recommended second training phase (evidence-based; do not start without a labelled side-view validation set): (1) build a human-verified side-view / smartphone validation set first; (2) train on **PIO crops plus side-view labelled data** (the existing model's own training data is undocumented, so source or label licensed side-view photographs), or fine-tune from `chicken_counter.pt` with a lower learning rate / frozen backbone and replay of side-view images; (3) rely on mixed batches so overhead scenes do not erase side views; (4) train longer (mAP50-95 was still rising), consider `max_det` above 300 only for the crowded originals; (5) re-run this exact evaluation plus the side-view check as a gate.

## Reproduce
```powershell
cd backend
python scripts/evaluate_pio_detector.py --split val  --detector legacy --label baseline --out docs/pio/eval_baseline_val.json
python scripts/evaluate_pio_detector.py --split val  --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --label candidate --out docs/pio/eval_candidate_val.json
python scripts/tune_pio_thresholds.py --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --out docs/pio/threshold_selection_candidate_val.json
python scripts/evaluate_pio_detector.py --split test --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --label candidate_A_default --out docs/pio/eval_candidate_test.json
python scripts/verify_onnx_parity.py --pt models/candidates/poultryscan_pio_yolo_v1.pt --onnx models/candidates/poultryscan_pio_yolo_v1.onnx --images datasets/prepared/pio_detection/images/val --glob "*__c*.jpg" --limit 60
python scripts/benchmark_detector_resources.py --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx
python scripts/compare_detectors_unlabelled.py --images static/debug_uploads --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --out docs/pio/unlabelled_disagreement.json
python scripts/visual_compare_detectors.py --base datasets/prepared/eval_dumps/baseline_test.json --cand datasets/prepared/eval_dumps/candidate_A_test.json
```
