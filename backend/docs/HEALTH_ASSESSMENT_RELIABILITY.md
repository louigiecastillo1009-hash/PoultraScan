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
