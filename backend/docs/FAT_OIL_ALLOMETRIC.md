# Adaptive fat / oil estimation (linear + experimental allometric)

## Why the 0.938 kg scan had no oil estimate (root cause)
Backend, not the frontend. `fat_oil_engine.estimate_fat_oil` deliberately withheld results outside the researchers'
1.6-2.5 kg range (`OUT_OF_SUPPORTED_RANGE` / `OIL_OUT_OF_RANGE`). Extending the linear model would not have fixed it:
at 0.938 kg `O = 71.58878505*W - 79.00934579` is **-11.86 g**, which is physically impossible. The reported
contradictions came from separate sources: four independent health statements, backend `severity = NONE` stored for
scans whose screening was `INSUFFICIENT_VISUAL_EVIDENCE`, "Appears normal" region rows under an unclear status, and
unconditional placeholder fallbacks.

## Selection (`services/fat_oil_engine.py`)
| Weight | Result |
|---|---|
| inside observed range 1.6-2.5 kg | **linear** models (unchanged coefficients), `research_regression` |
| outside it, `ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION=true`, inside the experimental range | **allometric** `Y = a*W^b`, `allometric_regression`, flagged `is_extrapolated`, not validated |
| otherwise | unavailable with a specific reason (`OIL_OUT_OF_RANGE`, `OIL_OUT_OF_EXPERIMENTAL_RANGE`, ...) |

Nothing is clamped, made absolute, substituted or blended. Physical consistency (finite positive weight, non-negative
values, oil <= fat <= body mass, 0-100 % yield, valid density) is checked for both forms; failure withholds the result.
Formulas and the 0.91 g/mL density live only in `services/fat_oil_science.py`. No average oil yield is used anywhere.

## Ranges (kept separate)
* **Observed research range** 1.6-2.5 kg: the only weights with measurements. Never redefined.
* **Experimental calculation range** 0.8-3.4 kg: *operational*, not scientific. Derived in
  `fat_oil_science.py` from application data (lightest scale-verified scan 0.936 kg, heaviest labelled live weight
  2.995 kg) with a 15 % margin, stored in the artifacts, overridable with `EXPERIMENTAL_FAT_OIL_MIN_KG/MAX_KG`
  (an override that would cut into the observed range is ignored).

## Training and artifacts
`python scripts/fit_fat_oil_models.py --allometric [--archive-existing]` fits log-log OLS from the research CSV and
writes `models/fat/allometric_fat_model.json` and `models/oil/allometric_oil_model.json` (status `experimental`;
never overwrites without `--archive-existing`, which keeps a timestamped `.bak`). Rollback: delete the two allometric
files or set the flag to `false`; the linear artifacts are untouched.
F = 73.31501682 W^1.29344294, O = 12.89867792 W^2.27147535. Back-transformation estimates the median response, not
the mean. Error from the input weight is propagated as `a*b*W^(b-1)*err`.

## Leave-one-chicken-out (n = 5)
| | MAE g | RMSE g | MAPE % | max abs g | max % | within 5/10/15 % | 100-MAPE |
|---|---|---|---|---|---|---|---|
| fat linear | 4.603 | 5.457 | 2.8104 | 8.732 | 5.39 | 4/5/5 | 97.19 |
| fat allometric | 3.746 | 4.696 | 2.2943 | 8.000 | 4.94 | 5/5/5 | 97.71 |
| oil linear | 2.544 | 2.949 | 4.9122 | 3.927 | 10.22 | 3/4/5 | 95.09 |
| oil allometric | 4.179 | 5.611 | 5.5416 | 10.897 | 10.90 | 3/4/5 | 94.46 |

Five chickens, and each fold at the weight extremes already extrapolates. This is **not** independent production
accuracy, and no measurement exists below 1.6 kg or above 2.5 kg: extrapolated values are unvalidated.

## Boundary behaviour (hybrid, not blended)
Moving up through 1.6 kg oil changes by -1.93 g and through 2.5 kg by +3.52 g (fat -1.12 g / +0.73 g), comparable to the leave-one-out error. A
single continuous model was not adopted because the linear coefficients must be preserved.

## Configuration
`ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION` defaults to **true** (developer authorisation, 2026-12-15); `=false` rolls back
to the 1.6-2.5 kg research range. Estimates outside that range stay labelled experimental, are bounded to 0.8-3.4 kg and pass
the physical-consistency gate; none is independently validated. Tests pin it to false (`tests/conftest.py`) unless they opt in.

## One-decimal weight truncation (fat/oil input only)
`services/fat_oil_science.truncate_weight_kg` (Decimal, ROUND_DOWN) is applied exactly once, inside
`fat_oil_engine.estimate_fat_oil`. 1.962 -> 1.9, 0.938 -> 0.9, 2.599 -> 2.5; non-finite, non-positive or
collapse-to-zero weights are unavailable. The raw weight is returned and stored next to it
(`raw_weight_kg`, `processed_weight_kg`, `display_weight_kg`, `weight_processing_method`). Market Readiness, weight
accuracy, the Kaggle/weight models and research collection keep using the raw weight. The researchers' own recorded
weights are already one decimal; their methodology (truncation vs rounding) is **not** documented in the repository,
so no claim is made about it. Truncation biases the input downwards by up to 0.099 kg (up to ~7 g of oil).

## Chicken 6 (reported 1.962 kg, scale reading)
Cause: the shipped linear models were applied at full precision (175.98 g fat, 61.45 g oil, 67.53 mL, 34.92 %), not
another model. Of the +8.18 mL error (vs 59.34 mL measured), ~60 % was weight precision and ~40 % is the regression's own
in-sample residual at 1.9 kg (+3.31 mL). After truncation: 168.69 g / 57.01 g / 62.65 mL / 33.80 %. This is one
chicken and is not evidence that truncation improves general accuracy.

## Architecture benchmark (`scripts/benchmark_fat_oil_architectures.py`, leave-one-chicken-out, n = 5)
| | oil MAE g | oil MAPE % | yield MAE pp | volume MAE mL | volume max mL | within 5/10/15 % |
|---|---|---|---|---|---|---|
| A direct linear | 2.544 | 4.912 | 1.212 | 2.796 | 4.315 | 3/4/5 |
| B direct allometric | 4.179 | 5.542 | 2.100 | 4.592 | 11.975 | 3/4/5 |
| C two-stage linear yield | 3.751 | 5.042 | 2.124 | 4.122 | 10.106 | 3/5/5 |
| C2 allometric fat + linear yield | 4.212 | 5.783 | 2.124 | 4.629 | 11.323 | 2/4/5 |
| C3 two-stage logit yield | 4.428 | 5.867 | 2.443 | 4.866 | 12.990 | 3/4/5 |

All candidates: coverage 100 %, 0 physically invalid. Selected: **A inside the observed range, B outside it**
(unchanged). The two-stage yield models were not activated. Models D/E (visual features) were **not evaluated**: no
verified photographs paired with the five extraction records exist. Choosing among five candidates on five chickens is
optimistic; this is development evidence, not independent validation.

## Open scientific question
Whether "Collected Fat" is fat only or fat plus skin is not stated in the repository, so the target keeps its
"collected fat" label until the researchers confirm.

## Numerical presentation policy and final validation

**Display policy (frontend only, `frontend/src/utils/scanPresentation.js`).** Primary estimated fat (g) and oil volume (mL) are shown as
whole numbers by *truncation* (`formatWholeEstimate`; positive values below 1 show `<1`; null/empty/NaN/Infinity/negative are
unavailable, never 0). Research details show 2 decimals, formatted once from the backend's full-precision values. Weight is the
backend's one-decimal truncated value. Totals sum the authoritative values and are truncated once. Display values never feed back into
calculation, validation, yield, export or storage. Example (1.962 kg): fat 168.69 g -> "168 g", oil 62.65 mL -> "62 mL"; the prediction error
versus the measured 162 g / 59.34 mL is unchanged.

**Reproduce:** `python scripts/report_fat_oil_validation.py` (A fitted, B leave-one-chicken-out, C photo scans = unavailable);
`python scripts/evaluate_unseen_fat_oil.py --predictions P.jsonl --measurements M.csv` (independent chickens only; refuses training ids,
post-measurement predictions, duplicates; never trains). Independent unseen-chicken accuracy is **pending**.
