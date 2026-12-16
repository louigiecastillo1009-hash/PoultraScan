# Health assessment reliability: why "Unclear" happened and what changed

Scope: visual health screening only (Healthy / Not Healthy / Retake Photo). Detection, weight, fat/oil and market-readiness rules,
providers and models are unchanged. Nothing here is a veterinary diagnosis, and none of the numbers below measure real-world
disease-detection accuracy.

## Causes found (confirmed in code, not assumed)

| # | Defect | Effect |
|---|--------|--------|
| 1 | A region rated `PARTLY_VISIBLE` never counted towards the "at least 4 regions" rule | Overhead, from-behind, head-down and partly hidden birds fell below the minimum and were called unclear |
| 2 | A sign reported in a `PARTLY_VISIBLE` region was discarded as a "contradiction" (only fully visible regions were trusted) | A visibly injured bird could become unclear instead of Not Healthy |
| 3 | The observation prompt asked for `UNCERTAIN` entries freely, left `usable`/`blurry` undefined and gave no guidance on rating partial views | Needless blocking uncertainties and "unusable" flags |
| 4 | No recovery: the first look was final. A tight box that clipped the head, or an answer with no region ratings, ended as unclear | Avoidable retakes |
| 5 | Farmer wording ("Unclear", raw model reasoning, region lists, "Missing") was shown per chicken | Confusing, developer-oriented results |

Not defects (verified): health never depended on a segmentation mask (it uses the stored box, so a failed mask cannot block it),
crops are keyed by the chicken's own database id, and the market-readiness rule already mapped health correctly.

## What changed

* **Rules** (`knowledge_base/screening_rules.json`, `services/health_validator.evidence_sufficient`): a bird is assessable when at
  least 4 regions are clearly visible (unchanged), **or** at least 4 are clearly or partly visible, at least 2 clearly, spanning at
  least 2 of head / body / limbs. A hidden part is never treated as normal; a bird of which one corner was seen is still a retake.
  `allow_partial_coverage` switches the old strict rule back on.
* **Partly visible regions** can now carry a real sign; only `NOT_VISIBLE` regions invalidate one.
* **Prompt** (`utils/health_observation.py`): lists what to look at, defines partial visibility, limits `UNCERTAIN` to one specific
  undecidable sign, defines `usable`/`blurry`, and says an empty observation list means nothing abnormal was seen in the visible parts.
  Reviewer prompts (`ai/agents.py`) state they only see text and may not invent photo content.
* **Structured result** on every screening (derived by the rule engine, never set by a model): `health_status`
  (`HEALTHY` / `NOT_HEALTHY` / `INSUFFICIENT_EVIDENCE`), `assessment_type`, `evidence_sufficient`, `visible_abnormalities`,
  `visible_regions`, `recommendation`. Existing status codes and stored fields are untouched, so history stays readable.
* **Bounded recovery** (`services/individual_assessment.recover_unresolved_health`, called in `AIPredictionService.predict`):
  a chicken whose result is insufficient/retake, and whose observation actually arrived, gets ONE wider-framed (35 % padding, same
  box centre) second look, all such chickens in ONE batched request, at most 6 per scan. The new observation goes through the same
  rule engine and replaces the first result only if it settles the question; otherwise the first result is kept and annotated.
  A misaligned, malformed or timed-out answer changes nothing. An existing weight guess is never replaced. Provider outages are
  left to the existing gap retry. `SCAN_HEALTH_RECOVERY=false` turns the step off.
* **Farmer UI**: Healthy (green) / Not Healthy (red) / Retake Photo (neutral); one disclaimer under the results; Show More shows
  Health, Observation, Recommendation only; no raw model text, reasons, region lists, conditions or confidence.

## Market readiness

Unchanged rule: health and weight stay separate. Healthy at or above 1.5 kg is Market Ready; healthy below it is Not Market Ready
(not "Not Healthy"); Not Healthy is never ready; unresolved health after recovery is Needs Review.

## Offline comparison (`scripts/evaluate_health_coverage.py`, 17 constructed cases, mocked answers)

| Rules | Healthy | Not Healthy | Retake | Needless retakes | Unsupported Healthy | Extra requests |
|-------|--------:|------------:|-------:|-----------------:|--------------------:|---------------:|
| Old coverage rule | 3 | 4 | 10 | 5 | 0 | 0 |
| New coverage rule | 5 | 4 | 8 | 3 | 0 | 0 |
| New rule + recovery | 7 | 5 | 5 | 0 | 0 | 2 (3 chickens recovered) |

Expected outcomes are defined by construction, and the "old" column keeps the partly-visible-sign fix (#2), so it understates the
old defect. This shows rule behaviour only. It does not show how often real photos are assessable or how accurate real
classifications are; that needs real photos with veterinary labels and, for the vision model, an authorised live run.

## Limits

* Visual screening cannot see appetite, breathing, temperature or internal disease; Healthy means no visible concern.
* The vision model's own ratings still decide what counts as visible; the rules cannot correct a model that rates a visible region hidden.
* The 4 / 2 / 2 coverage numbers are design parameters, like the existing minimum, pending veterinary review.
* Recovery adds at most one extra batched request per 4 unresolved chickens, only in scans that have some. Its real success rate is unmeasured.

---

# Precision refinement: fewer false "Not Healthy" results, same sensitivity

## What was already safe (verified in code, left alone)

* The verdict is made **locally**: `health_engine.screen_chicken` + `health_validator.determine_status`. Groq and the other reviewers
  never classify; they can only dispute a sign from the list they were sent, and a dispute moves it to "uncertain" (never to Healthy).
  Reviewer replies are schema-checked, restricted to the chicken indexes and symptom ids that were sent, and cannot add a finding.
* Reviewers never receive weight, market status, fat or oil, so a light bird cannot be called unhealthy by them. Groq already runs at
  temperature 0.1 (`ai/providers.py`); the vision model at 0.2. Neither was changed: there is no labelled live set to justify it.
* Each chicken is observed from its own crop and results are matched by explicit `image_N` ids, never by position alone.
* Insufficient evidence is never forced to Healthy; strict scan completeness, secondary vision recovery and market readiness are untouched.

## Confirmed causes of false "Not Healthy"

| # | Cause (code) | Effect |
|---|--------------|--------|
| 1 | `determine_status`: **any single OBSERVED sign** (even a nonspecific one) = Not Healthy, and the vision schema had no way to say "faint", "this is a shadow" or "that is the neighbouring bird" | Ruffled/uneven feathers, dirt, a pale comb under odd light, a damp eye, a resting posture or natural skin became Not Healthy |
| 2 | The prompt told the model to report signs, but not to check them against ordinary explanations or against which bird they belong to | Neighbour's wound in the crop, shadows and reflections reported as findings |
| 3 | After review, a disputed sign left the chicken unresolved with no second look | A healthy bird the reviewers doubted ended as Retake Photo |

## What changed

* **Evidence qualifiers** (optional, on each observation; `schemas/analysis_schema.py`): `clearly_visible`, `on_target`,
  `normal_cause` (fixed list: shadow, dirt, lighting, reflection, normal skin/feathers, breed or age, resting posture, other bird,
  background object). Garbled values become "not given"; an answer without them is judged exactly as before.
* **Rules** (`health_validator.qualify_observed_sign`, lists in `screening_rules.json`), from structured fields only, never free text:
  * not on the target bird, or caused by another bird / the background: **set aside** (recorded under `photographic_artifacts`);
  * nonspecific, easily mistaken signs (ruffled feathers, soiled feathers, pale comb, hunched look) with a named ordinary cause:
    **set aside as normal** (recorded under `normal_variations`);
  * feather loss, eye discharge, skin changes with a named ordinary cause: set aside only if a **second, wider look** also names one;
  * a wound, bleeding, swelling, deformity or any serious sign the observer doubts: **never** set aside. It cannot be a finding on a
    doubt and cannot become Healthy; the chicken stays unresolved and gets the second look.
  * No numeric confidence threshold was added.
* **Local consistency check** (`services/health_consistency.py`, applied to every chicken after review, no request): Not Healthy needs a
  supported sign this chicken's own observation supplied (or a serious farmer report); Healthy needs sufficient coverage, no unresolved
  and no observed sign; invented or foreign symptom ids are not evidence. A contradiction becomes "insufficient evidence" (or Not Healthy
  if a visible sign exists), never an invented Healthy. Result: `consistency`.
* **Prompts**: the vision prompt asks for the qualifiers and to describe evidence, not interpret it (+676 characters, same single
  request per chunk); the reviewer prompt defines when to answer supported / possibly normal / unsupported and says weight, market
  status, fat and oil are never health evidence.
* **Second look after review**: a chicken whose sign review or the consistency check set aside gets the same single wider-framed look
  recovery already gives, only for those chickens, once. `SCAN_HEALTH_RECOVERY=false` turns it off.
* **Structured result** adds `normal_variations`, `photographic_artifacts`, `uncertain_signs`, `partly_visible_regions` and
  `provenance` (observer, local rules, review stages completed, whether a second look settled it). Existing fields are unchanged.
* **Farmer UI**: unchanged (it already shows Healthy / Not Healthy / Retake Photo, "No visible health concerns detected.", the supported
  observation and recommendation, and one disclaimer). None of the new fields is displayed.

## Offline comparison (`scripts/evaluate_health_precision.py`)

20 constructed cases (10 healthy-looking, 10 with a visible abnormality). **Old-style answers** are what the previous prompt produced
(a shadow or a resting posture simply reported as a sign); **new-style answers** are what a model following the new prompt would say.

| | TP | TN | FP | FN | Insufficient | Precision | Recall | Specificity | FP rate | Extra requests |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Old rules and answers | 10 | 2 | 8 | 0 | 0 | 0.56 | 1.00 | 0.20 | 0.80 | 0 |
| New, one look | 7 | 6 | 0 | 0 | 7 | 1.00 | 0.70 | 0.60 | 0.00 | 0 |
| New + one wider second look | 9 | 10 | 0 | 1 | 0 | 1.00 | 0.90 | 1.00 | 0.00 | 4 (mocked scans) |

Insufficient cases are counted as not detected / not cleared. The one false negative is deliberate and listed: the model wrongly calls
real feather loss "normal" on **both** looks. Every clearly visible injury (open wound, bleeding, swollen eye, facial swelling, feather
loss with skin damage, drooping wing) stays Not Healthy on the first look, and a real wound wrongly blamed on a shadow stays unresolved
(never Healthy) until the second look sees it.

**This is not accuracy.** The cases are built to contain the mimics we worry about (hence the 0.80 old false-positive rate), the labels
are by construction, and nothing says how often the live vision model sets the qualifiers correctly. That needs independently labelled
photographs (ideally with veterinary review) and an authorised live run. No live request was made.

## Limits

* The vision model still decides what it sees and whether to name an ordinary cause; the rules cannot correct a model that does so wrongly
  (two wrong looks in a row can clear a real feather loss). Reviewers see text only.
* The lists of "easily mistaken" signs and the second-look rule are design choices pending veterinary review, like the coverage numbers.
* Healthy still means "no visible concern", never disease-free; the visual-screening disclaimer is unchanged.
