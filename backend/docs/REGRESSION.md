# Weight and oil regression: collecting data, fitting, deploying

The scanner has **no built-in coefficients**. A regression model exists only when you fit one from
real, scale-weighed birds. Until then weight comes from a typed scale weight or, as a clearly
labelled fallback, the AI visual estimate. Nothing in this repository contains experimental results.

## What each number means

| Quantity | How it is obtained |
|---|---|
| Actual weight | Weighing scale, typed or confirmed by you (highest priority) |
| Regression weight | `models/weight_model.json`, from calibrated length and width (needs the marker in the photo) |
| AI visual estimate | Rough guess from the same Gemini request that screens health. Unvalidated |
| Predicted extracted oil (g) | `models/oil_model.json`, fitted from your extractions. Without it, the experimental research regression below is used (inside 1.6-2.5 kg) or oil is reported unavailable; the old fixed-percentage assumption is retired |
| Oil yield (%) | `extracted oil g / initial fat g x 100`, only from two measured values. Never an estimate |
| Percentage error | `abs(estimate - actual) / actual x 100` |
| MAPE | mean of the percentage errors |
| Scanner Accuracy Score | `100 - MAPE` (a research-defined score, not classification accuracy or confidence) |

Total live weight is **not** fat weight. Initial fat weight is the weighed fat removed from the bird.

## 1. Collect

1. Scan each bird with the calibration marker (10 cm card) on the same surface: side view, about 1 m,
   even light. Photograph the same bird at a few distances if you want the consistency check.
2. Weigh the bird on a scale. Open the result card, **Add actual measurements**, enter the weight,
   a **Bird ID** (same ID for every photo of the same bird), camera distance, breed and age.
3. After extraction, enter **initial fat weight (g)** and **extracted oil weight (g)** on the same card.
   Oil yield % is then calculated.
4. Or work in bulk: **Research CSV** on the results page downloads your scans. Fill in
   `actual_weight_kg`, `initial_fat_g`, `extracted_oil_g` (and optionally `chicken_id`, `breed`,
   `age_days`, `camera_distance_cm`, `notes`) and upload it with
   `POST /api/research/measurements/import` (body: the CSV text, content type `text/csv`).
   Rows are validated: grams typed as kg, negative numbers, oil above fat, other people's chickens
   and duplicate ids are rejected and listed by row number.

Aim for at least 30 different birds across the weight range you care about. The fitter refuses
fewer than 20.

## 2. Fit (offline, no GPU, no paid service)

```
cd backend
python scripts/fit_weight_model.py measurements.csv     # writes a CANDIDATE in models/candidates/
python scripts/fit_oil_model.py    measurements.csv     # writes a CANDIDATE in models/candidates/
python scripts/evaluate_scanner.py measurements.csv     # AI vs regression vs actual
python scripts/model_registry.py approve weight models/candidates/<file>.json   # review metrics, then approve
python scripts/model_registry.py approve oil    models/candidates/<file>.json
python scripts/model_registry.py rollback weight        # restore the previous approved model
```

Approval re-runs the server's own validation, archives the model it replaces in `models/archive/`,
and activates the candidate. Scans never train or switch models; they only read the active files.
`GET /api/research/accuracy` reports MAE, MAPE, R2 and the Scanner Accuracy Score for your own
weighed birds, using the ORIGINAL predictions (stored separately from the actual weight).

The 20-bird minimum is an implementation choice, not a figure from the project research: it is the
smallest sample for which a held-out, by-bird evaluation is not dominated by chance. More birds
across the weight range you care about is better; do not lower the minimum to activate a model.

* Evaluation is grouped K-fold **by bird**, so photos of one bird are never in both train and test.
* The fitter prints which rows it dropped and why.
* It writes nothing, and exits with code 3, if the result would be rejected at load time
  (held-out R2 not above 0, fewer than 20 birds, non-finite coefficients, bad range).
* Weight model: `ln(weight_kg) = intercept + b1*ln(length_cm) + b2*ln(width_cm)`.
  Oil model: `extracted_oil_g = intercept_g + slope_g_per_kg * live_weight_kg`.

## 3. Deploy

Commit the generated `backend/models/weight_model.json` (and `oil_model.json`) and push. Render
redeploys with them; no environment variable or retraining is needed. The deploy log prints a
`[MODELS]` line at startup, and `GET /api/scan/runtime` shows `models.weight_model` /
`models.oil_model` with `configured`, `version`, `problems` and `metrics`. A rejected file is
reported as `WEIGHT_MODEL_INVALID` with the reasons; the app keeps working without it.

## Camera distance

The marker converts pixels to centimetres, which removes the first-order effect of camera distance
for things on the marker plane. A bird is raised above that plane and measured from an axis-aligned
box, so some distance dependence remains. The fit script records the per-bird spread of predictions
across distances (`metrics.distance_consistency`) so this can be measured instead of assumed.


## Experimental collected-fat / extractable-oil regression (research data, 5 chickens)

* Data: `datasets/chicken_oil/research/oil_yield_results.csv` (+ `dataset_metadata.json`; git-ignored). Observed: live weight, collected fat, extracted oil. Recorded derived values (yield %, volume) are kept in separate columns. Density 0.91 g/mL is the researchers' documented conversion assumption.
* Two independent OLS fits on live weight: collected fat (g) and extracted oil (g). Oil is predicted directly (never fat x a yield); volume = oil / density. No average oil yield exists anywhere in prediction.
* Fit / validate (offline, numpy only): `python scripts/fit_fat_oil_models.py` writes `models/fat/experimental_fat_model.json` and `models/oil/experimental_oil_model.json`; `python scripts/benchmark_fat_oil_models.py` writes `datasets/chicken_oil/results/benchmark_report.json` (leave-one-chicken-out, exploratory comparison, hypothetical weight-error sensitivity). The fit script refuses to overwrite an `approved` artifact.
* Runtime: `services/fat_oil_engine.py` (no dataset, no AI call, no ML framework). Supported weight 1.6-2.5 kg; outside it, or if fat/oil are physically inconsistent, the estimate is withheld with a structured reason (never clamped or extrapolated).
* Disable without affecting scanning: `FAT_OIL_ESTIMATION_ENABLED=false`. Rollback: disable the flag; the migration `d7e2a9c4b1f8` is additive and reversible (`alembic downgrade c5d8e1f3a7b2`).
* Status is **experimental** (5 chickens): not independent production accuracy. Fat/oil research labels come only from user/lab-entered measured values, never from these predictions.
