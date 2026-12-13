# Distance-robust weight prediction: ROI, scale-aware features, angle, tiers, provenance

Reproduce (from `backend/`): `python scripts/benchmark_distance_consistency.py [--live] [--synthetic]`
-> `datasets/chicken_weight/results/distance_consistency.json`. Tests: `python -m pytest tests/test_distance_robust.py`.

## Confirmed cause of the 1.50 kg
The value is the vision observer's rough `visual_weight_kg` guess, used as the last fallback when no scale reading,
typed weight or calibrated regression exists. Measured on 137 stored predictions: 99 % are multiples of 0.05 kg and
1.5 / 1.2 / 1.8 are the most common; against the 14 scans with a trustworthy scale or typed weight it has MAPE 23.9 %,
3/14 within +-10 %, mean 1.41 kg vs 1.73 kg actual. No calibration existed (all 3 photos: `NO_MARKER`). Scan 121 read the
scale (2.134 kg) so its final weight was right; scan 122 (scale `NOT_LEGIBLE`) fell back to the 1.50 guess.
Not a hardcoded default, regression or experimental model. Distance is not the sole cause: the guess ignores size cues.

## What was added
| module | role |
|---|---|
| `scan_cv/roi.py` | branches A original / B chicken-only normalised ROI / C original geometry; aspect-preserving, mask-aligned, exact round-trip mapping, explicit box anchor, no label input |
| `scan_cv/distance_features.py` | pixel / normalised / calibrated (only with valid marker) / relative-depth features with units + provenance |
| `scan_cv/view_angle.py` | top vs non-top from geometry (balanced acc. 0.94 on 134 Kaggle + 9 local frames); named side/front/rear/oblique only from explicit evidence; otherwise `unknown`; model routing by supported angle |
| `services/scan_quality_tier.py` | good / limited / insufficient per task; size floor 150 px measured by downscaling (shape stable to ~146 px, drifts at ~104 px) |
| `services/weight_selection.select_with_provenance` | one evidence-ordered selection + provenance; AI guess withheld when evidence is insufficient; never a default |
| `utils/user_messages.WEIGHT_HINTS` | short guidance (move closer, whole chicken, hold steady, side/overhead, avoid zoom) shown through the existing hint line |
| `.gitignore` (root) | `/backend/datasets/` |

In the live request path only the angle label, tier and selection run (microseconds). ROI (~30 ms) and features (~8 ms)
are used by the benchmark; they are not called per request. No new model, no new provider request, no distance multiplier.

## Measured findings (grouped leave-one-chicken-out, 29 chickens, strict production framing)
| config | n/cov | MAE kg | MAPE % | +-5/10/15 % | worst % |
|---|---|---|---|---|---|
| D1 existing pipeline | NOT_EVALUABLE (provider keys in backend/.env return HTTP 401; see Follow-up) | | | | |
| D2 ROI appearance | NOT_EVALUABLE (same) | | | | |
| D3 normalised shape | 29 / 74 % | 0.242 | 10.8 | 21/59/86 | 41 |
| D4 calibrated geometry | NOT_EVALUABLE (no marker anywhere) | | | | |
| D5 shape + relative depth | 21 / 54 % | 0.271 | 12.0 | 14/62/81 | 44 |
| D6 angle-compatible | 28 / 72 % | 0.249 | 11.0 | 29/57/86 | 37 |
| D7 multi-frame median | 29 / 74 % | 0.248 | 11.0 | 24/55/83 | 37 |
| D8 nested selection | 29 / 74 % | 0.263 | 11.6 | 17/55/83 | 41 |
| ref: median baseline | 29 / 74 % | 0.246 | 11.3 | 28/76/76 | 44 |
| ref: pixel area+aspect | 29 / 74 % | 0.268 | 11.6 | 28/62/83 | 56 |

No configuration beats the median baseline in a way the data can distinguish; **none reaches 80 % within +-10 %**
(best D3 59 %, median baseline 76 %) and MAPE is ~11 % (target <= 10 %). Multi-frame did not improve accuracy.
Within-chicken spread across frames (D3 single frame): mean range 0.13 kg, 76 % of chickens <= 0.2 kg.

**Kaggle has no real camera-distance variation** (fixed overhead camera, no metadata; within-video long-axis CV 4.3 %,
between-chicken 14 %). Real distance robustness cannot be validated there.
**Synthetic zoom-out (not real distance):** normalised shape spread across scales 0.033 kg (CV 0.6 %), pixel-area model
0.43 kg with bias -0.42 kg at 0.5x. Coverage falls with zoom-out (detections 55-69 %, strict framing 41 % / 0 %).
ROI re-analysis on tight crops: the production detector finds no chicken in 22/29 crops even at 1.0x, so branch B cannot
feed back into detection; it is for appearance models only. D4/D5-under-zoom not evaluated.
**Cross-dataset (Kaggle -> 5 local photos):** ungated D3/D5 MAPE 88 % / 87 %, 0 % within +-10 %; the D6 angle gate rejects
all 5 (coverage 0 %), so the overhead model is never applied to handheld photos. Overhead candidate stays non-activated.

## The 2.13 kg chicken (diagnostic development samples, one animal; NOT independent validation)
| photo | actual | previous | new | prev. error | new error |
|---|---|---|---|---|---|
| close | 2.13 | final 2.134 (scale read, scan 121); stored AI guess 1.50 | scale reading 2.134 (unchanged path) | guess 29.6 % | 0.2 % (scale) |
| medium | 2.13 | no stored scan for this photo | tier `limited`; no number (no calibration, no supported model, AI provider unavailable) | n/a | n/a |
| far | 2.13 | no stored scan for this photo | tier `insufficient` (`INSUFFICIENT_FRAMING`), guidance "Move closer" | n/a | n/a |
The 1.50 kg figure (scan 122) cannot be mapped to a specific photo with certainty. Live D1/D2 calls could not run: **correction** - the first attempt did not load `.env`; with `.env` loaded Gemini and
OpenRouter both return HTTP 401 Unauthorized, so no new AI estimate exists. No accuracy improvement for medium/far is
demonstrated; the change is that an unsupported guess is no longer shown for an insufficient capture, and provenance says
why. Feature stability across the three photos: pixel features CV 43-81 %, normalised 7-33 % (pose differs between photos).

## Fat / oil
Engine untouched (1.6-2.5 kg, 0.91 g/mL, no average yield, no extrapolation). Propagation (calculation only): D8 weights
-> 23 in range, 6 out of range (withheld); mean |oil| diff vs actual-weight oil 16 g, |fat| 26 g on 13 chickens; the
median baseline lands out of range for all 29. Not measured fat/oil accuracy.

## Limitations
Only 29-39 independent Kaggle chickens; overhead only. Named side/front/rear/oblique views are not benchmarked. Tier
thresholds beyond the 150 px floor reuse existing framing limits. No marker => no calibrated weight. Provider outage
blocks D1/D2. Rollback: remove the new modules/tests, revert the additive edits in `weight_selection.py`,
`ai_prediction_service.py` (`_effective_values`, `_attach_scan_method`, `_status_extras`), `schemas`, `user_messages.py`, root `.gitignore`.

## Follow-up: complete tables and answers (all numbers from `results/distance_consistency.json`)
Reproduce: `python scripts/benchmark_distance_consistency.py --observer --synthetic [--crop-dir DIR]` (from `backend/`; the
synthetic step is cached/resumable). `--observer` uses the app's own observer path and needs valid provider keys.

| config | n / coverage | MAE | RMSE | MAPE | 100-MAPE | +-5/10/15 % | worst % | max abs kg | within-chicken frame spread (mean range / std) |
|---|---|---|---|---|---|---|---|---|---|
| D1 existing pipeline | not evaluable | | | | | | | | |
| D2 ROI appearance | not evaluable | | | | | | | | |
| D3 shape | 29 / 74 % | 0.242 | 0.292 | 10.8 | 89.2 | 21/59/86 | 41 | 0.73 | 0.132 kg / 0.051 |
| D4 calibrated | not evaluable (no marker) | | | | | | | | |
| D5 shape+depth | 21 / 54 % | 0.271 | 0.332 | 12.0 | 88.0 | 14/62/81 | 44 | 0.78 | 0.224 kg / 0.087 |
| D6 angle-gated | 28 / 72 % | 0.249 | 0.295 | 11.0 | 89.0 | 29/57/86 | 37 | 0.66 | 0.126 kg / 0.050 |
| D7 multi-frame | 29 / 74 % | 0.248 | 0.294 | 11.0 | 89.0 | 24/55/83 | 37 | 0.66 | one value per chicken |
| D8 nested | 29 / 74 % | 0.263 | 0.316 | 11.6 | 88.4 | 17/55/83 | 41 | 0.73 | D3 chosen 28/29: D3 spread applies |
| median baseline | 29 / 74 % | 0.246 | 0.320 | 11.3 | 88.7 | 28/76/76 | 44 | 0.77 | - |
| mean baseline | 29 / 74 % | 0.264 | 0.316 | 11.7 | 88.3 | 31/48/83 | 39 | - | - |
| pixel area+aspect | 29 / 74 % | 0.268 | 0.366 | 11.6 | 88.4 | 28/62/83 | 56 | 1.34 | 0.43 kg across synthetic zoom-out |

Existing AI guess (history, 14 scans with a trustworthy weight, NOT independent chickens, local photos): MAE 0.437,
RMSE 0.529, MAPE 23.9, 100-MAPE 76.1, within 5/10/15 % = 0/21/36, max error 0.91 kg (43.7 %), bias -0.32 kg; a
leave-one-out mean on the same scans: MAPE 28.6. These are a different population from Kaggle: not comparable row by row.

Per-photo (one 2.13 kg chicken): D3 ungated 2.45 / 2.62 / 2.64 kg (close/medium/far; +15 / +23 / +24 %), D5 not computed
(no depth features), D6 rejected all three (angle unknown). The overhead model returns ~2.4-2.7 kg for every local
photo whatever its weight (0.94-2.16 kg): it carries no information about these photos.
Median baseline: the 29 labelled weights have median 2.50 kg, so its leave-one-out predictions are 2.510-2.522 kg, just above
the fat/oil engine's 2.5 kg ceiling: all 29 are "out of range" by up to 0.02 kg. A boundary effect of the Kaggle weight
distribution, not a bug; the engine correctly refuses to extrapolate.
ROI from stored data: `roi.from_stored(image, stored_center_box, stored_segmentation)` rebuilds the chicken-only ROI from
the saved box + `contour_norm`, pixel-identical to the live-detection ROI on both photos tested, with no detector call.
