# Intelligent multi-model detection and adaptive missed-chicken recovery: evaluation

Date: 2026-12-16. Status: **research finding only. Nothing was activated, no production code was changed, nothing was committed.**
Machine-readable: `docs/recovery/analysis.json`, `resources.json`, `original_loss_stages.json`, `summary.json`; frozen criteria: `docs/recovery/acceptance_criteria.yaml` (sha256 starts `b6f464d0d1757354`, written before any strategy was scored). Reproduce: `scripts/evaluate_recovery.py infer --model {original,pio_v1,gel_v2}`, `scripts/measure_recovery_resources.py`, `scripts/analyze_recovery.py`.

## 1. Decision

**C under the frozen mapping: no strategy cleared every pre-registered criterion on both the development and the final pool.**
Read it with this nuance, which the mapping's own note anticipates: the closest strategy (D, conditional GEL V2 recovery) cleared every criterion on the development pool and missed the final pool by two single guards. All of its evidence is overhead imagery, which is the original detector's weakest domain. The smartphone/side-view domain the scanner actually serves has **no labelled data**, so an improvement there can neither be shown nor ruled out. Practically this is **D: insufficient target-domain evidence**, and overhead success is not promoted. The GEL V2 rejection is not reversed or weakened by anything below.

## 2. What was and was not measured

| Item | Status |
|---|---|
| Pools | Dev: GEL held-out dev (120 images) + PIO val 1-6 crops (204). Final: GEL test (150) + PIO test crops (204). Both final pools are *previously inspected research benchmarks*, used once for scoring, after selection on dev. |
| Smartphone / side-view boxes | **Do not exist.** Not measured. |
| Equipment hard negatives (human-verified) | **Do not exist.** Not measured. Blocker, see section 9. |
| `research_local/recognition_eval` (178 Wikimedia photos, 195 files) | **Diagnostic only.** Counts were read by eye in an earlier session, so they are neither independent nor human-verified. Used only for the C9 guard. |
| Ground truth in simulated inference | Never used to accept a box. Stored beside predictions and read only by the scorer. |
| AI providers / quota | None called. No training, no Kaggle, no dataset download. |

## 3. Where verified chickens are lost (Phase A)

Stage-by-stage, with what could be measured:

| Stage | Finding |
|---|---|
| Never detected | **Dominant loss on overhead data.** Of birds in 1-6 bird images, the original detector never finds (even at a 0.25 floor) 148/210 (dev GEL), 183/252 (final GEL), 632/714 (dev PIO), 613/714 (final PIO). |
| Confidence-filtered | Small: only 25, 23, 22, 33 further birds are found by the original between 0.25 and 0.5. Lowering the threshold or promoting weak boxes cannot fix this. |
| NMS / 50-box cap | Matters only for crowded (>6) images: GEL V2 raw recall 94.6% is cut by the 50-box cap (Phase 2 finding). For 1-6 bird images the application filters remove 2 of 238 GEL V2 boxes. |
| Box-size / aspect rejection | Included in the production-filter path above; negligible for 1-6 bird images. |
| Validator-rejected, readiness-excluded | Unmeasured here: they act on candidates that exist. Verified-chicken identity is decided by the object validator, untouched by this study. |
| Lost in assessment / persistence | Audited in `ASSESSMENT_COMPLETENESS_EVALUATION.md`. A verified chicken is never discarded for a failed measurement. |

Consequence: the misses on this data are *detector blind spots*, not threshold or post-processing losses.

## 4. Complementarity (Phase B)

Ground truth is used here only to say who found which bird. **Oracle recall is an upper bound, not an achievable result.**

| Pool | GT birds | Original | PIO V1 | GEL V2 | Oracle union | none of 3 |
|---|---|---|---|---|---|---|
| GEL dev | 3447 | 15.2% | 50.4% | 55.9% | 62.3% | 1299 |
| GEL final | 4186 | 18.0% | 52.0% | 60.1% | 67.4% | 1364 |
| PIO dev | 714 | 8.4% | 84.0% | 77.0% | 86.8% | 94 |
| PIO final | 714 | 9.5% | 82.6% | 81.0% | 87.0% | 93 |

GEL final membership (O=original, P=PIO V1, G=GEL V2): G only 520, P only 230, O only 49, O+P 27, O+G 75, P+G 1319, all three 602, none 1364. The original finds almost nothing the candidates miss (49 birds), while the candidates find many the original misses (GEL V2 recovers 1,839 and PIO V1 1,549 birds the original missed on GEL final). New false positives against the original: GEL final PIO V1 79, GEL V2 40; PIO final 59 and 61. The model-by-group-size and per-domain breakdown is in `analysis.json` (`complementarity.*.by_group`). The two candidates mostly find the *same* birds (P+G 1319), so stacking both adds little over one.

Why this is only weak evidence for the application: the original's recall here (9-18%) reflects an overhead domain it was not built for. That says the candidates see overhead birds the original cannot; it does not say they see birds the original misses on a smartphone photo.

## 5. Strategy comparison (Phase C): final pool, per domain

Triggers use evidence from the original detector's own output (no GT). They were selected on dev only, with at most 40% of images firing, maximising correct recovered birds minus 2 x wrongly added boxes: **trigger `no_detections` (the original found nothing)**, GEL V2 at conf 0.5 with append-non-overlap fusion; PIO V1 at conf 0.6 with union + hard NMS. The "fewer than six birds" rule and an always-on trigger were not used. Latency uses the **measured** candidate cold load (56 ms), see section 7.

| Strategy | Domain | Precision | Recall | Exact 1-6 | FP/image | Mean added ms | p95 ms | Invoked |
|---|---|---|---|---|---|---|---|---|
| A original | GEL | 0.939 | 0.183 | 6.9% | 0.037 | 0 | 285 | 0% |
| | PIO | 0.602 | 0.095 | 4.9% | 0.221 | 0 | 193 | 0% |
| B original + existing recovery (tiles) | GEL | 0.882 | 0.298 | 12.5% | 0.125 | 1646 | 2918 | 99% |
| | PIO | 0.605 | 0.097 | 4.9% | 0.221 | 5.7 | 228 | 2% |
| C original + targeted crops | GEL | 0.943 | 0.198 | 8.3% | 0.037 | 247 | 914 | 59% |
| | PIO | 0.592 | 0.099 | 5.4% | 0.240 | 60 | 417 | 33% |
| D original + conditional GEL V2 | GEL | 0.929 | 0.464 | 34.7% | 0.113 | 51 | 397 | 25% |
| | PIO | 0.782 | 0.346 | 25.5% | 0.338 | 73 | 364 | 37% |
| E original + conditional PIO V1 | GEL | 0.910 | 0.242 | 11.1% | 0.075 | 68 | 459 | 25% |
| | PIO | 0.797 | 0.347 | 27.0% | 0.309 | 91 | 452 | 37% |
| F adaptive selection | n/a | | | | | | | |

**F was not evaluated as a separate arm.** Choosing D versus E per image needs a router trained or validated on target-domain data; none exists, and dev-selecting one on overhead data would only learn the overhead domain. The dev-selected D/E configurations *are* the adaptive part of this study (evidence-triggered, candidate chosen on dev).

Fusion methods compared on dev for the selected trigger (GEL V2, conf 0.5): append-non-overlap recovered 212 birds with 13 wrong boxes, union + hard NMS 212 / 14, Gaussian soft-NMS 212 / 13, and the weighted-box-fusion agreement vote 167 / 3. The first three are equivalent because the trigger only fires when the original found *nothing*, so there is almost nothing to fuse. WBF is a genuine trade: fewer false boxes, fewer recovered birds; the pre-registered objective (recovered minus 2 x wrong) preferred append. Firing rates of all triggers tried on dev: no detections 29%, small boxes 25%, at group limit 10%, crowded 6% (all within the 40% cap); weak candidates 46%, no-detection-or-weak 76% and any-signal 83% (over the cap, so ineligible). Candidate boxes stay provisional and go through object validation.

### Criteria outcome (frozen thresholds, no change)

| Strategy | Dev GEL | Dev PIO | Final GEL | Final PIO | C8 | C9 |
|---|---|---|---|---|---|---|
| B | C7 fails | C1, C2 fail | C1, C3, C7 fail | C1, C2 fail | pass | n/a |
| C | C1, C2, C7 fail | C1, C2 fail | C1, C2, C7 fail | C1, C2 fail | pass | n/a |
| **D** | **all pass** | **all pass** | **C6 fails** | **C3b fails** | pass | **pass** |
| E | C1 fails | all pass | C1, C2, C6 fail | all pass | pass | **fails** |

D's two misses, stated plainly: on GEL final one extra empty-frame detection (the camera timestamp overlay "49", a known overlay, not equipment), and on PIO final the false-positive rate rises 0.117 per image against a 0.10 limit. Adjusting a trigger or threshold now to rescue them would be tuning on the final pool; it was not done.

## 6. Answers to the ten questions

1. **GEL V2 recovering what the original missed:** yes on overhead data (final GEL: exact 1-6 6.9% to 34.7%, 71 birds recovered for 6 wrong boxes), but it fails two frozen guards and is unverified on smartphone photos.
2. **PIO V1:** yes on PIO-style crops (exact 4.9% to 27.0%), but weaker than GEL V2 on GEL and it fails the side-view guard C9.
3. **Original-model crop recovery (C):** no. Gains were 1.4 points exact on GEL and 0.5 on PIO; most missed birds are never seen by the original at any confidence. Existing tile recovery (B) helps GEL (+5.6 points) at 1.6 s mean added latency, near the 3 s limit.
4. **Best exact count:** D on GEL (34.7%), E on PIO (27.0%; D 25.5%). Overhead only.
5. **Fewest false positives:** A on GEL (0.037), C-equal; on PIO A (0.221). Every recovery strategy trades false positives for recall.
6. **Where chickens are lost:** mostly never detected (section 3), not filtered.
7. **Coverage without changing the formulas:** yes in principle; coverage depends on weight availability and range, not on the coefficients (see the assessment documents). Nothing here touches the regression.
8. **Deployment fit:** D passes C8: whole-process peak RSS is 232.9 MB (original only), 262.8 MB (both resident, +29.9 MB) or 233.7 MB (candidate loaded, used and released, +0.8 MB), against a +60 MB limit. Cold load 56 ms. This is the laptop; a small server was not measured.
9. **More training needed:** not to settle this question. What is missing is labelled smartphone data, not another model.
10. **Next test:** the smartphone protocol in `docs/SMARTPHONE_VALIDATION_PROTOCOL.md`, with equipment negatives.

## 7. Resource measurements (C7, C8)

Each scenario in its own process (`scripts/measure_recovery_resources.py`, `docs/recovery/resources.json`): application import 166.9 MB; original loaded and run, peak 232.9 MB, load 132 ms, steady detect 138 ms; candidate cold load 55.8 ms. The first analysis used an assumed 500 ms load cost and reported C7 failures for D; it was replaced by this measured value as the criteria file declared it would be, with thresholds untouched. Dev selection does not depend on latency, so the selected configuration is unchanged by that substitution.

## 8. Experimental flag

Nothing was implemented: the criteria were not met, and the brief says to add no production code if evidence does not support it. Existing switches are unchanged (`CHICKEN_DETECTOR_MODEL=candidate`, default off; rollback is unsetting it).

## 9. Blockers and what is not covered

- No human-verified equipment negatives. The tool exists (`scripts/collect_hard_negatives.py`, collect then finalize, split by photo hash, human-verification gate). Without them, equipment false positives from any candidate are unmeasured.
- No labelled smartphone data (`scripts/smartphone_benchmark.py`).
- The diagnostic set's counts are not independent. Two measured guard results from it: D adds boxes on 0 of the non-chicken images and lowers chicken-category exact agreement by 0.9 points; the existing tile recovery B adds boxes on 14 non-chicken images.
- Hard-negative evaluation, mixed equipment scenes and browser testing of recovery were not possible. No Chrome session was connected.

## 10. Next step

Run the smartphone protocol and collect equipment negatives. Do not enable GEL V2 for conditional recovery before that evidence exists; the pre-registered criteria and the unchanged `analyze_recovery.py` can score it unchanged against that new data.
