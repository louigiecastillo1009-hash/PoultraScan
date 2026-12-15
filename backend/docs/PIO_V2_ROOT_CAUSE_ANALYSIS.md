# PoultryScan V2: why V1 failed, and what that implies

Evidence date 2026-12-15. Numbers come from `docs/PIO_MODEL_EVALUATION.md`, `docs/pio_v2/scale_shift_diagnosis.json` and `docs/pio_v2/resolution_val_v1.json`.
Anything not measured is labelled as such.

## What V1 was

A YOLOv8n fine-tuned from COCO `yolov8n.pt` on the PIO overhead broiler-house dataset only (crop-based, 640 px). It was **rejected**: it won clearly on PIO and failed
on side-view chickens. The production detector `models/chicken_counter.onnx` was never replaced.

## What V1 did well and badly (held-out PIO test crops, application inference path)

| | Existing detector | V1 candidate |
|---|---|---|
| Precision / recall | 0.602 / 0.095 | 0.905 / 0.826 |
| mAP50 | 0.145 | 0.869 |
| Exact count | 4.9 % | 57.8 % |
| MAE (chickens per image) | 2.97 | 0.68 |
| Detects "more than 6" correctly | 39 % | 100 % |

On the **side-view photographs we could look at** (see the caveat below) V1 found fewer chickens than the existing detector.

## Caveat that changes how much weight those photographs carry

The 90 "photographs" used for the V1 side-view check were crops/variants of only about **10 distinct scenes** from `static/debug_uploads/`, and those look like web/stock-style or
AI-generated images of unknown licence, not phone photographs from the app's users. Earlier text that treated them as 90 independent samples overstated the evidence. They support
**qualitative regression checks only**. They are not a benchmark and are never used for training, selection, or any reported accuracy.

## Hypotheses tested

| Hypothesis | Test | Result | Verdict |
|---|---|---|---|
| H1. The domain gap is mainly **object scale**: PIO birds are tiny (median ~21 px at 640 input), phone-photo birds are large | Paste each of the 10 scenes at 1.0, 0.5, 0.33, 0.25, 0.15 of its size on a neutral canvas so side-view birds reach PIO-like sizes; count detections for existing and V1 | Existing detector keeps most detections down to 0.25 (8 of 10 scenes still detected at 0.25, 6 at 0.15). **V1 collapses**: 7 scenes with any detection at 1.0, 3 at 0.5, 2 at 0.33, 0 at 0.25 | **Refuted as the main cause.** If V1 merely lacked a large-bird prior, shrinking should have helped it |
| H2. V1 learned **viewpoint/appearance** of overhead broilers (white blobs on litter, seen from above) and does not recognise a bird seen from the side | Same experiment, plus visual panels | V1 fails on side-view birds at *every* size, including PIO-like sizes | **Supported** (consistent evidence, not proof: cause of every miss was not individually confirmed) |
| H3. Inference resolution would fix small or crowded cases | V1 `.pt` on the **validation** crops at 640 / 800 / 960 | exact 60.3 % / 60.8 % / 52.9 %; MAE 0.54 / 0.58 / 0.66; latency 101 / 158 / 232 ms (PyTorch CPU) | **No benefit** above 640, worse at 960 and slower. Keep 640 |
| H4. The V1 labels are noisy in a way that depresses counting | Error analysis of V1 false positives | 56 % of false positives touch a crop edge; cause: V1 crops keep >= 70 % visible birds and ignore < 15 %, leaving half-labelled slivers and unlabelled neighbours | **Supported (label-protocol artefact).** Part of the "62 FP" is the dataset's crop policy, not the network. V2 uses a stricter policy (section below) |
| H5. The ONNX conversion distorts V1 | PyTorch vs ONNX parity on crops | 51 of 60 crops identical counts, mean matched IoU 0.969 | **Not the cause** (small discrepancies exist; they are logged) |

## Root cause (stated at the strength the evidence allows)

1. **Single-domain training.** V1 saw only overhead CCTV. Nothing taught it that a side-view bird, with legs, a visible head and a ground contact, is a chicken. (Supported by H1-H2.)
2. **Starting from COCO and fine-tuning on one domain** is a classic recipe for losing general "bird" knowledge; the existing detector, whose training data is undocumented, still detected side-view chickens in the 10-scene check (qualitative only). (Plausible; not isolated by an ablation yet. The V2 pilots A vs B vs C exist precisely to test it.)
3. **Crop labelling policy** produced label noise at crop borders (H4), which depresses precision and exact counting for PIO crops too.
4. **No application-domain validation set** meant V1 could be tuned and selected on PIO alone. V2 adds a smartphone benchmark and a pre-registered selection rule.

## What V1 still shows is achievable

On PIO crops a nano model reaches mAP50 0.87 and recognises over-limit scenes 100 % of the time, and the ONNX contract `(1,3,640,640) -> (1,5,8400)` and CPU cost (~140 ms, ~92 MB idle) match the production detector. So the architecture and runtime are fine; **the data mix is the problem.**

## V2 implications (design decisions)

* Initialise from the **existing production weights** (domain-aware: it already recognises side-view chickens) and compare, in equal-settings pilots, against the V1 weights and COCO.
* Train on a **mixture** (PIO + side-view + verified phone photos), with a conservative learning rate and a short frozen-backbone stage to limit catastrophic forgetting.
* Replace V1 crops with the **strict clean-crop policy**: every labelled bird is >= 95 % inside the window, and any bird with 2-95 % inside rejects the window (YOLO has no ignore regions, so a half-cut bird would otherwise be a false negative or a poisoned positive). V1's val/test crops are kept (`crop_v1`, never trained on) so V1 results remain comparable.
* Judge by a **pre-registered, domain-aware rule** (`training/pio_v2/selection_rule.yaml`) in which smartphone exact counting leads, and PIO and over-limit performance are guards, not goals.

## Measured clean-crop yield (the policy works but is finite)

| Split | crops in the real build (`preparation_report.json`) | quota (34 per count 1-6, train 160 per count) |
|---|---|---|
| train | 591 | 960 |
| val | 118 | 204 |
| test | 204 | 204 |

An earlier feasibility run with the same code and a different random draw gave 599 / 136 / 204, so the exact numbers depend on the draw; the conclusion does not: train and val do not reach their quotas.
The 3-6 chicken buckets are the ones that run short. **Likely** reason (not separately verified): overhead broiler photographs are dense, so a window holding exactly 3-6 birds with none cut by its border is rare.
The shortfall is reported rather than padded; the mixture plan reports unique counts, never augmented or repeated ones.
