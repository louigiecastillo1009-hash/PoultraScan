"""Per-chicken independence for the shared assessment (single and multiple scans use the same AIPredictionService.predict).

Two guarantees live here, both outside HTTP, auth and group validation:
  * retry_missing_observations: a chicken whose vision result is missing (its chunk failed, or the answer carried no
    weight although the bird is eligible) is retried ONCE, selectively and in one batched request keyed by position
    (the stable id). Nothing is invented: a retry that still fails leaves the result unavailable.
  * finalize_isolated: one chicken's persistence failure cannot discard another chicken's finished assessment.
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

MAX_RETRY_CROPS = 6


def _eligible_for_weight(chicken) -> bool:
    """Only a chicken that still NEEDS a visual estimate: no calibrated, scale or user weight already exists."""
    return (getattr(chicken, "validation_status", None) in (None, "READY", "AI_CONFIRMED")
            and getattr(chicken, "calibrated_weight_kg", None) is None
            and getattr(chicken, "measured_weight_kg", None) is None)


def retry_missing_observations(observe, crops, notes, observations, chickens, want_weight: bool = True) -> dict:
    """Fill gaps in `observations` IN PLACE. `observe(crops, notes) -> (observations, meta)`.
    Gap A: observation is None.  Gap B: eligible chicken, visible, usable image, but no visual_weight_kg.
    For gap B only the weight field is adopted, so a retry can never flip health findings."""
    # A missing weight is only treated as an OMISSION (worth a paid retry) when the model did give weights for other
    # birds in this scan; if it gave none, it is refusing or unable, and retrying would just double the cost.
    others_weighed = any(getattr(o, "visual_weight_kg", None) is not None for o in observations if o is not None)
    wanted = []
    for i, (obs, chicken) in enumerate(zip(observations, chickens)):
        if obs is None:
            wanted.append((i, "missing"))
        elif (want_weight and others_weighed and _eligible_for_weight(chicken) and getattr(obs, "chicken_visible", True)
              and getattr(obs, "visual_weight_kg", None) is None
              and getattr(getattr(obs, "image_quality", None), "usable", True) is not False):
            wanted.append((i, "no_weight"))
    wanted = wanted[:MAX_RETRY_CROPS]
    usage = {"requested": len(wanted), "recovered": 0, "requests": 0, "recovered_indices": [],
             "requested_indices": [i for i, _ in wanted]}
    if not wanted:
        return usage
    try:
        picked = [notes[i] if i < len(notes) else None for i, _ in wanted]
        sub = [crops[i] for i, _ in wanted]
        retried, meta = observe(sub, picked) if any(picked) else observe(sub)
        usage["requests"] = meta.get("requests", 0)
    except Exception as exc:  # noqa: BLE001 - a retry must never break the scan
        logger.warning("assessment retry failed: %s", type(exc).__name__)
        return usage
    if len(retried) != len(wanted):
        return usage                       # misaligned answer: never zip (would attach one bird's data to another)
    for (i, kind), new in zip(wanted, retried):
        if new is None:
            continue
        if kind == "missing":
            observations[i] = new
            usage["recovered"] += 1
            usage["recovered_indices"].append(i)
        elif getattr(new, "visual_weight_kg", None) is not None and getattr(new, "chicken_visible", True):
            observations[i] = observations[i].model_copy(update={"visual_weight_kg": new.visual_weight_kg})
            usage["recovered"] += 1
            usage["recovered_indices"].append(i)
    return usage


UNRESOLVED_HEALTH = ("INSUFFICIENT_VISUAL_EVIDENCE", "RESCAN_REQUIRED")


def recover_unresolved_health(observe, wide_crop, observations, screenings, screen, chickens=None, only=None) -> dict:
    """Bounded, in-place recovery of chickens whose health could not be settled from the first look.

    WHY: a tight box can clip the head or feet, and a model answer can omit its region ratings; the same bird is often
    assessable from a wider framing. Only chickens whose rule-engine result is "insufficient evidence" / "retake" AND whose
    observation actually arrived (a provider outage is not a crop problem) get ONE more look, all in ONE batched request keyed by
    position (the stable id), capped at MAX_RETRY_CROPS. Nothing is repeated until a result "looks right":
      * the new observation goes through the SAME rule engine (`screen`), so Healthy still needs real coverage and no unresolved
        sign, and any visible abnormality is reported as such;
      * it replaces the old result only if it settles the question; otherwise the first result is kept (and says it was retried);
      * a misaligned answer is discarded entirely (never zipped), so one chicken's result can never land on another.
    Weight is untouched unless the chicken had no visual weight at all (then the new look's labelled guess is kept, as with the
    existing missing-weight retry).
    `observe(crops) -> (observations, meta)`, `wide_crop(i) -> bytes`, `screen(observation) -> screening dict`.
    `only`: restrict to these positions (used after review, so a chicken is never given a second look twice).
    """
    wanted = [i for i, (obs, scr) in enumerate(zip(observations, screenings))
              if (only is None or i in only)
              and obs is not None and scr.get("status") in UNRESOLVED_HEALTH and not scr.get("provider_unavailable")][:MAX_RETRY_CROPS]
    usage = {"attempted": len(wanted), "resolved": 0, "requests": 0, "resolved_indices": [], "unresolved_indices": []}
    if not wanted:
        return usage
    try:
        retried, meta = observe([wide_crop(i) for i in wanted])
        usage["requests"] = meta.get("requests", 0)
    except Exception as exc:  # noqa: BLE001 - recovery must never break a scan
        logger.warning("health recovery failed: %s", type(exc).__name__)
        return usage
    if len(retried) != len(wanted):
        return usage
    for i, new in zip(wanted, retried):
        old = screenings[i]
        outcome = {"attempted": True, "initial_status": old.get("status"), "resolved": False}
        if new is not None:
            fresh = screen(new)
            if fresh.get("status") not in UNRESOLVED_HEALTH and not fresh.get("provider_unavailable"):
                if old.get("visual_weight_kg") is not None or old.get("visual_weight_note"):
                    fresh["visual_weight_kg"] = old.get("visual_weight_kg")     # an existing weight guess is never replaced
                outcome["resolved"] = True
                fresh["health_recovery"] = outcome
                observations[i] = new
                screenings[i] = fresh
                usage["resolved"] += 1
                usage["resolved_indices"].append(i)
                continue
        old["health_recovery"] = outcome
        usage["unresolved_indices"].append(i)
    return usage


def _field(obj, name, default=None):
    """Read a field from an observation model or a plain dict."""
    return obj.get(name, default) if isinstance(obj, dict) else getattr(obj, name, default)


def recover_missing_visual_weight(observe, wide_crop, observations, screenings, chickens, skip=()) -> dict:
    """Visual-weight fallback, run AFTER the scale attempt (scale first, then visual estimate).

    Applies to a verified chicken that still has no weight evidence at all: no typed / calibrated weight, no verified scale
    reading, and no visual estimate in the first answer. That includes a SINGLE chicken (the earlier omission retry needs other
    birds' weights as evidence of an omission, which a single scan never has). ONE batched request, capped at MAX_RETRY_CROPS,
    on a wider-framed crop (context the tight crop lacked; it adds no physical measurement information). Only the labelled visual
    weight is adopted: health, scale and every other field are untouched, nothing is invented, and an unusable answer leaves
    the weight unavailable. Chickens in `skip` were already retried by the earlier omission pass (never asked twice).
    `observe(crops) -> (observations, meta)`, `wide_crop(i) -> bytes`."""
    from services.weight_selection import verified_scale
    wanted = []
    for i, (obs, scr, chicken) in enumerate(zip(observations, screenings, chickens)):
        if i in skip or obs is None or scr.get("provider_unavailable") or not _eligible_for_weight(chicken):
            continue
        if scr.get("visual_weight_kg") or scr.get("visual_weight_note") or verified_scale(scr):
            continue
        if getattr(obs, "chicken_visible", True) is False or getattr(getattr(obs, "image_quality", None), "usable", True) is False:
            continue
        wanted.append(i)
    wanted = wanted[:MAX_RETRY_CROPS]
    usage = {"requested": len(wanted), "recovered": 0, "requests": 0, "recovered_indices": []}
    if not wanted:
        return usage
    try:
        retried, meta = observe([wide_crop(i) for i in wanted])
        usage["requests"] = meta.get("requests", 0)
    except Exception as exc:  # noqa: BLE001 - recovery must never break a scan
        logger.warning("visual weight recovery failed: %s", type(exc).__name__)
        return usage
    if len(retried) != len(wanted):
        return usage                       # misaligned answer: never zip
    for i, new in zip(wanted, retried):
        weight = _field(new, "visual_weight_kg") if new is not None else None
        if weight and _field(new, "chicken_visible", True) is not False:
            old = observations[i]
            observations[i] = ({**old, "visual_weight_kg": weight} if isinstance(old, dict)
                               else old.model_copy(update={"visual_weight_kg": weight}))      # the weight field only
            screenings[i]["visual_weight_kg"] = weight
            screenings[i]["visual_weight_recovery"] = "wide_view"
            usage["recovered"] += 1
            usage["recovered_indices"].append(i)
    return usage


def finalize_isolated(db, finalize, items) -> tuple[list, list]:
    """Run `finalize(*item)` for every chicken in its OWN savepoint. Returns (results, failures)."""
    results, failures = [], []
    for chicken, args in items:
        nested = db.begin_nested()
        try:
            results.append(finalize(*args))
            nested.commit()
        except Exception as exc:  # noqa: BLE001 - isolate, log the type only (no image or credential data)
            nested.rollback()
            logger.error("assessment_failed chicken=%s kind=%s", getattr(chicken, "id", None), type(exc).__name__)
            failures.append({"detected_chicken_id": chicken.id, "tracking_id": chicken.tracking_id,
                             "validation_status": "ASSESSMENT_ERROR", "requires_rescan": True,
                             "reason": "We could not finish this chicken. Scan again to retry.",
                             "estimated_weight": None, "reason_code": "ASSESSMENT_FAILED"})
    return results, failures


# ------------------------------------------------------------------------------------------------ shared assessment
from dataclasses import dataclass, field  # noqa: E402

CANNOT_ASSESS = "CANNOT_ASSESS"


@dataclass
class ChickenContext:
    """Everything ONE verified chicken needs, keyed by its stable database id (never by list position)."""
    chicken: object                  # DetectedChicken: id, original-image bounding box, scan_photo_id, validation + geometry fields
    crop: bytes                      # the crop taken from the ORIGINAL photo at the stored coordinates
    angle: str | None
    observation: object              # this chicken's vision observation (None = the provider returned nothing for it)
    screening: dict                  # health screening computed from that observation
    visual_weight_enabled: bool = True

    @property
    def chicken_id(self):
        return self.chicken.id


@dataclass
class IndependentAssessment:
    chicken_id: int
    classification: dict
    insights: dict | None
    eligibility: dict = field(default_factory=dict)


def assess_verified_chicken(ctx: ChickenContext) -> IndependentAssessment:
    """The ONE authoritative per-chicken assessment step, used by single AND multiple scans and independent of HTTP, auth,
    group validation and persistence. It never looks at another chicken, so a group restriction or another bird's failure
    cannot block this bird's evaluation. It decides ELIGIBILITY separately for each measurement; it produces no number.

    Method priority is unchanged and applied later by AIPredictionService._effective_values:
    measured / scale / user weight > approved calibrated regression > unvalidated visual estimate (labelled) > unavailable.
    """
    from services.health_engine import legacy_disease_label
    from services.weight_evidence import assess, small_frame_allowed

    screening, chicken = ctx.screening, ctx.chicken
    unavailable = bool(screening.get("provider_unavailable"))
    classification = {
        "disease_name": legacy_disease_label(screening["status"]),
        "confidence_score": None,                    # never fabricated
        "reasoning": " ".join(screening["reasons"]),
        "framing": "OK",
        "model_used": "n/a" if unavailable else "phke+gemini-observer",
        "screening": screening,
    }
    status_code = getattr(chicken, "validation_status", None)
    guess = screening.get("visual_weight_kg")
    visual = {"eligible": False, "reason": None, "guess_offered": bool(guess)}
    insights = None
    if not ctx.visual_weight_enabled:
        visual["reason"] = "VISUAL_WEIGHT_DISABLED"
    elif not guess:
        visual["reason"] = "VISION_NO_WEIGHT_RETURNED" if not unavailable else "VISION_PROVIDER_UNAVAILABLE"
    elif classification["disease_name"] == CANNOT_ASSESS or unavailable:
        visual["reason"] = "VISION_RESPONSE_INVALID"
    elif status_code not in (None, "READY", "AI_CONFIRMED") and not small_frame_allowed(chicken):
        visual["reason"] = "DETECTION_NOT_READY"
    else:
        evidence = assess(chicken, screening)
        if evidence["sufficient"]:
            visual["eligible"] = True
            insights = {"estimated_weight": guess, "weight_confidence": None}
        else:                                        # ask for a better scan rather than show a number
            visual["reason"] = evidence["reason"]
            screening["visual_weight_note"] = evidence["reason"]
    eligibility = {
        "object_verified": True,                     # only verified chickens are ever persisted (DetectionService._require_verified)
        "counted": True,
        "calibrated_geometry": getattr(chicken, "weight_eligibility", None) == "ELIGIBLE",
        "visual_weight": visual,
        "health": status_code in (None, "READY", "TOO_CLOSE", "TOO_FAR", "INSUFFICIENT_FRAMING", "AI_CONFIRMED") and not unavailable,
    }
    return IndependentAssessment(chicken.id, classification, insights, eligibility)
