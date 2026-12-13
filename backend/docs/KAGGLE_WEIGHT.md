# Kaggle "Inferring Broiler Chicken Weight" - audit, manifest and evaluation

Source: lucasheilbuthh, v2 (Kaggle). Extracted at `backend/dataset/Dataset/` (git-ignored by `backend/.gitignore`: `dataset/` and
`datasets/`; no file is tracked). The dataset is read-only and is never deployed (Render deploys tracked files only; there is no
Docker/Render packaging file in the repo to update).

## What the data actually is (confirmed by audit, `manifests/kaggle_audit.json`)
| Part | Finding |
|---|---|
| `Videos/` | 46 mp4, all 1920x1080 (20 @30 fps, 21 @120 fps, 5 @~30), 281 s total. **45 carry a weight in the filename** (`2.385Kg(1).mp4`, kg, 3 decimals); `Video1.mp4` has none. |
| `Pictures/` | 1,645 JPG (1920x1080), `train/val/test` = 549/548/548. **Frames cut from the same videos**, numbered, no weight, no recorded picture->video mapping. Split interleaved by frame number, so neighbouring frames of one video sit in different splits (segmentation-training leakage in the original work). |
| `Json_Files/` | COCO + VIA **instance-segmentation** labels (category `chicken`). No weight field anywhere. |
| `ML_Models/Segmentation` | Detectron2 `.pth` (pickle) - **never loaded** here. |
| `ML_Models/Infeering_Weight` | Tiny Keras SavedModel (6 inputs -> Dense 512 tanh -> 1). |
| Licence | No licence file in the data. Kaggle page says CDLA-Permissive-1.0 (not verifiable from the files). |
| Corrupt / duplicate files | none / none |

## Original methodology (from `TrainWeight.ipynb`, read as text, never executed)
Feed-forward net on **6 tabular features** read from `peso.csv` on the authors' Google Drive, target `Peso`; an `Ângulo` column
is dropped. **That CSV is not in the dataset**, the 6 feature names are never stated, and the min-max normalisation statistics were
fitted on the training split and **not saved** with the model. The evaluation uses a random row-level `train_test_split`, so
frames of one chicken can be on both sides (leakage). Consequence: **the pretrained weight model cannot be reproduced or reused
(benchmark config D = NOT_APPLICABLE)**, and its published error is not independent evidence.

## Verified weight labels (`manifests/kaggle_video_manifest.csv`)
45 labelled videos, 39 distinct weights, range 1.755-2.995 kg. All 45 labels also appear in the authors' `TakePictures.ipynb` name
list. How the birds were weighed is **not documented**. Same-weight videos (2.385, 2.445, 2.460, 2.600, 2.705 kg) may be one bird
filmed again, so they share a `group_id`. **Independent chickens: 39 to 45, not thousands.** Pictures are excluded from weight
training (no label, no mapping).

## Commands (all resumable; run from `backend/`)
```
python scripts/audit_weight_dataset.py            # -> datasets/chicken_weight/manifests/kaggle_audit.json
python scripts/build_weight_manifest.py           # -> kaggle_video_manifest.csv, kaggle_manifest_summary.json
python scripts/extract_video_frames.py            # bounded (<=8 sharpest frames/video) -> processed/kaggle_frames/
python scripts/extract_kaggle_features.py --depth # production detector+segmentation (no AI call), cached
python scripts/evaluate_kaggle_weight.py          # -> results/kaggle_weight_evaluation.json
```
Tests: `python -m pytest tests/test_kaggle_weight_pipeline.py`.

## Measured results (39 labelled chicken groups, 345 frames, leave-one-chicken-out; `results/*.json`)
**Detector coverage (production detector + segmentation, strict framing policy):** 211/345 frames (61%) had no chicken detected;
97 eligible frames (28%); 29/39 chickens covered. Overhead barn video is a poor fit for the current detector.

**Six pre-declared configurations (all reported).** Different chickens are scored by different models (depth needs a mask), so
the like-for-like set below is the fair comparison. On the **same 26 chickens**:

| model | MAE kg | MAPE % [95% chicken bootstrap] | within 5/10/15 % | worst |
|---|---|---|---|---|
| mean baseline | 0.282 | 12.5 [9.0, 16.3] | 23/38/85 | 38% |
| median baseline | 0.264 | 12.3 [8.0, 17.0] | 23/73/73 | 44% |
| area ridge | 0.191 | 8.0 [5.7, 10.4] | 42/69/85 | 21% |
| area+aspect ridge | 0.192 | 8.1 [6.1, 10.0] | 31/62/88 | 17% |
| area+aspect+depth ridge | 0.179 | 7.5 [5.8, 9.2] | 35/62/100 | 14% |

On the 29 chickens the baselines could score, area-based models were **worse** than the mean (14-15 %) because three chickens had
degenerate masks (errors up to 125 %). Intervals overlap; differences between the silhouette configurations are within noise.
The median baseline already reaches 73 % within +-10 % because the weights cluster, so that metric barely discriminates.
**The target of 8/10 chickens within +-10 % is NOT met by any model.** Extra shape/depth sets (`kaggle_weight_extras.json`,
post-hoc) change MAPE by <1 point: no evidence that any extra feature helps.

**Cross-dataset (Kaggle -> 5 verified local smartphone photos): complete failure**, 0 % within +-10 % for every configuration
(MAPE 78 % for the mean baseline, 104-268 % for the silhouette models). Top view and side view are not interchangeable, and the
local birds (0.9-2.1 kg) lie below the Kaggle range (1.76-3.0 kg).

**Gemini/OpenRouter photo-only baseline: UNAVAILABLE** (29/29 attempts: `budget_exhausted`, `unsupported`); not a result.
Marker-based regression, calibrated cm, landmarks and the original pretrained model: NOT_APPLICABLE (no marker/camera height,
no top-view landmarks, unusable model).

**Preserved, not activated:** `models/candidates/weight_candidate_topview-kaggle-G_area_aspect_depth_ridge-26chickens.json`
(experimental, top-view only, never validated on handheld photos; the production loader rejects its schema).
Reason for choosing it: best of the six declared configurations; optimistic because scored on the chickens it was picked from.

**Downstream fat/oil (calculation, not measured accuracy):** every 100 g of weight error moves fat by 11.8 g and oil by 7.2 g
(7.9 mL). A 0.18 kg MAE would mean about +-21 g fat / +-13 g oil, versus about +-33 g / +-20 g for the mean baseline. Kaggle has no
fat or oil labels, so it cannot improve those regressions; only 20/39 of its birds fall in the 1.6-2.5 kg supported range.
