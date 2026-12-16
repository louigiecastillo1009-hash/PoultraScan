"""Assessment completeness: the ONE place that decides whether a verified chicken's assessment is complete.

Pure functions over the per-chicken result the scan already returns. They never estimate, never call a provider and never
write a number: they only classify what exists and say what is missing and why, so a partial assessment is never shown
or counted as complete, and a verified chicken is never dropped because one measurement failed.

States (per chicken)
  complete                weight, fat, oil and a health result all exist
  recover_locally         a valid weight exists but fat/oil are missing and the local regression applies -> recompute
                          (deterministic arithmetic; no AI provider is involved)
  needs_clearer_view      no usable weight and the cause is a capture problem the farmer can fix by rescanning
  blocked_unsupported     the weight is outside every supported regression range (fat/oil are withheld, never invented)
  provider_unavailable    no weight because the analysis service was unavailable: retry later
  partial                 something valid exists but the reason does not fit the above (kept, never hidden)

Coverage counts use only chickens that actually HAVE the value; a missing value is never treated as zero.
"""
from __future__ import annotations

import math

COMPLETE = "complete"
RECOVER_LOCALLY = "recover_locally"
NEEDS_CLEARER_VIEW = "needs_clearer_view"
BLOCKED_UNSUPPORTED = "blocked_unsupported"
PROVIDER_UNAVAILABLE = "provider_unavailable"
PARTIAL = "partial"

_UNSUPPORTED_OIL = ("OIL_OUT_OF_RANGE", "OIL_OUT_OF_EXPERIMENTAL_RANGE", "OIL_INCONSISTENT")
_CAPTURE_CODES = ("TOO_CLOSE", "TOO_FAR", "PARTLY_VISIBLE", "OBSTRUCTED", "BLURRY", "POOR_LIGHTING", "IMAGE_UNUSABLE",
                  "INSUFFICIENT_FRAMING", "DETECTION_NOT_READY")

ACTIONS = {
    COMPLETE: None,
    RECOVER_LOCALLY: "Fat and oil are being calculated from the estimated weight.",
    NEEDS_CLEARER_VIEW: "Capture a clearer view of this chicken.",
    BLOCKED_UNSUPPORTED: "The estimated weight is outside the supported fat and oil estimation range.",
    PROVIDER_UNAVAILABLE: "The analysis service was temporarily unavailable. Scan again to retry.",
    PARTIAL: "Some measurements could not be completed for this chicken.",
}


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _codes(chicken: dict) -> set[str]:
    out: set[str] = set()
    for key in ("weight_status", "oil_status"):
        for reason in (chicken.get(key) or {}).get("reasons") or []:
            if isinstance(reason, dict) and reason.get("code"):
                out.add(str(reason["code"]))
    trace = chicken.get("assessment_trace") or {}
    out.update(str(c) for c in trace.get("reason_codes") or [])
    return out


def has_weight(chicken: dict) -> bool:
    w = chicken.get("effective_weight")
    return _num(w) and w > 0


def has_fat(chicken: dict) -> bool:
    return _num(chicken.get("estimated_fat_g")) and chicken["estimated_fat_g"] >= 0


def has_oil(chicken: dict) -> bool:
    return (_num(chicken.get("estimated_oil_g")) and chicken["estimated_oil_g"] >= 0) or (
        _num(chicken.get("effective_oil_ml")) and chicken["effective_oil_ml"] >= 0)


def has_health(chicken: dict) -> bool:
    """A health result exists when the chicken was assessable; an unavailable provider is NOT a Healthy result."""
    if chicken.get("assessable") is False:
        return False
    return chicken.get("screening_status") is not None or chicken.get("healthy") is not None


def assess_chicken(chicken: dict) -> dict:
    weight, fat, oil, health = has_weight(chicken), has_fat(chicken), has_oil(chicken), has_health(chicken)
    codes = _codes(chicken)
    missing = [name for name, ok in (("weight", weight), ("fat", fat), ("oil", oil), ("health", health)) if not ok]
    if not missing:
        state = COMPLETE
    elif weight and (not fat or not oil):
        from services import fat_oil_engine
        est = fat_oil_engine.estimate_fat_oil(chicken["effective_weight"],
                                              weight_source=chicken.get("weight_method") or chicken.get("weight_source"))
        if est.get("status") == "OK":
            state = RECOVER_LOCALLY                    # the regression applies right now; an earlier pass simply omitted it
        elif est.get("reason") in _UNSUPPORTED_OIL or codes & {"FAT_OIL_OUT_OF_SUPPORTED_RANGE", "FAT_OIL_INCONSISTENT"}:
            state = BLOCKED_UNSUPPORTED
        else:
            state = PARTIAL
    elif not weight:
        if "VISION_PROVIDER_UNAVAILABLE" in codes or chicken.get("assessable") is False and not codes & set(_CAPTURE_CODES):
            state = PROVIDER_UNAVAILABLE
        elif codes & set(_CAPTURE_CODES) or chicken.get("requires_rescan"):
            state = NEEDS_CLEARER_VIEW
        else:
            state = PARTIAL
    else:
        state = PARTIAL                                 # weight, fat and oil exist but no health result
    return {"state": state, "complete": state == COMPLETE, "has": {"weight": weight, "fat": fat, "oil": oil, "health": health},
            "missing": missing, "action": ACTIONS[state], "recoverable_locally": state == RECOVER_LOCALLY}


def _pct(n: int, d: int) -> float | None:
    return None if d == 0 else round(n / d * 100.0, 1)


def summarize(chickens: list[dict], skipped: list[dict] | None = None) -> dict:
    """Scan-level coverage over VERIFIED chickens (assessed + those that could not be finished). Never counts a missing
    value as zero and never reports a scan complete while any verified chicken is incomplete."""
    skipped = skipped or []
    per = [assess_chicken(c) for c in chickens]
    verified = len(chickens) + len(skipped)
    w = sum(p["has"]["weight"] for p in per)
    f = sum(p["has"]["fat"] for p in per)
    o = sum(p["has"]["oil"] for p in per)
    h = sum(p["has"]["health"] for p in per)
    full = sum(1 for p in per if p["has"]["weight"] and p["has"]["fat"] and p["has"]["oil"])
    done = sum(1 for p in per if p["complete"])
    return {"verified_chickens": verified, "weight": w, "fat": f, "oil": o, "health": h, "complete_measurements": full,
            "complete_assessments": done,
            "coverage_pct": {"weight": _pct(w, verified), "fat": _pct(f, verified), "oil": _pct(o, verified),
                             "health": _pct(h, verified), "complete_measurements": _pct(full, verified),
                             "complete_assessments": _pct(done, verified)},
            "all_complete": verified > 0 and done == verified and not skipped,
            "needs_attention": [{"index": i, "state": p["state"], "action": p["action"]} for i, p in enumerate(per) if not p["complete"]]
                               + [{"index": None, "state": NEEDS_CLEARER_VIEW, "action": ACTIONS[NEEDS_CLEARER_VIEW]} for _ in skipped]}


def recover_missing_fat_oil(db, scan_session_id: int | None = None, limit: int = 500) -> dict:
    """Idempotent LOCAL recovery for saved predictions that have a valid weight but no fat/oil (for example scans saved
    before the experimental range was enabled). Updates the EXISTING AIPrediction row; never creates a chicken, a
    prediction or a scan, never calls a provider, never changes a weight, and never overwrites a stored fat/oil value.
    Weight comes from the chicken's own selected weight (services.ai_prediction_service._effective_values)."""
    from models.ai_prediction import AIPrediction
    from models.detected_chicken import DetectedChicken
    from services import fat_oil_engine
    from services.ai_prediction_service import AIPredictionService
    q = db.query(AIPrediction).join(DetectedChicken, DetectedChicken.id == AIPrediction.detected_chicken_id)
    if scan_session_id is not None:
        q = q.filter(DetectedChicken.scan_session_id == scan_session_id)
    q = q.filter(AIPrediction.estimated_fat_g.is_(None), AIPrediction.estimated_oil_g.is_(None)).limit(limit)
    out = {"examined": 0, "recovered": 0, "unsupported": 0, "no_weight": 0}
    for pred in q.all():
        out["examined"] += 1
        chicken = db.query(DetectedChicken).filter(DetectedChicken.id == pred.detected_chicken_id).first()
        info = AIPredictionService._effective_values(chicken, pred)
        if info["effective_weight"] is None:
            out["no_weight"] += 1
            continue
        est = fat_oil_engine.estimate_fat_oil(info["effective_weight"], weight_source=info["weight_method"])
        if est.get("status") != "OK":
            out["unsupported"] += 1
            continue
        pred.estimated_fat_g = est["estimated_fat_g"]
        pred.estimated_oil_g = est["estimated_oil_g"]
        pred.estimated_oil_ml = est["estimated_oil_ml"]
        pred.oil_method = est["method"]
        import json
        pred.fat_oil_estimate = json.dumps(fat_oil_engine.record_of(est, internal=True))
        out["recovered"] += 1
    if out["recovered"]:
        db.flush()
    return out


def recover_results(db, chickens: list[dict]) -> dict:
    """Automatic, in-flow recovery run by AIPredictionService.predict for EVERY scan before the response is built.

    For each chicken that has a valid weight but no fat/oil while the local regression applies, recompute them (same
    deterministic function, no provider, weight not re-estimated), update THAT chicken's existing AIPrediction row inside its
    own savepoint and patch the result dict, then re-classify. A chicken that cannot be recovered keeps its valid values and
    its specific state. Never creates rows, never touches another chicken."""
    import json
    from models.ai_prediction import AIPrediction
    from services import fat_oil_engine
    from services.measurement_status import oil_status
    out = {"attempted": 0, "recovered": 0, "failed": 0}
    for c in chickens:
        a = assess_chicken(c)
        c["assessment_completeness"] = a
        if not a["recoverable_locally"] or c.get("estimated_oil_g") is not None:
            continue            # an oil value from another activated model is never replaced; only a calculation that is MISSING
        out["attempted"] += 1
        nested = db.begin_nested()
        try:
            est = fat_oil_engine.estimate_fat_oil(c["effective_weight"], weight_source=c.get("weight_method") or c.get("weight_source"))
            if est.get("status") != "OK":
                nested.rollback()
                out["failed"] += 1
                continue
            rec = fat_oil_engine.record_of(est, internal=True)
            pred = db.query(AIPrediction).filter(AIPrediction.id == c.get("ai_prediction_id")).first()
            if pred is not None:
                pred.estimated_fat_g, pred.estimated_oil_g = est["estimated_fat_g"], est["estimated_oil_g"]
                pred.estimated_oil_ml, pred.oil_method = est["estimated_oil_ml"], est["method"]
                pred.fat_oil_estimate = json.dumps(rec)
            nested.commit()
        except Exception:  # noqa: BLE001 - recovery must never break a scan
            nested.rollback()
            out["failed"] += 1
            continue
        public = {k: v for k, v in est.items() if k not in ("individual_yield_estimate_pct", "diagnostic")}
        c.update(estimated_fat_g=est["estimated_fat_g"], estimated_oil_g=est["estimated_oil_g"],
                 estimated_oil_ml=est["estimated_oil_ml"], effective_oil_ml=est["estimated_oil_ml"],
                 oil_method=est["method"], oil=public, fat_oil=fat_oil_engine.public_record(rec),
                 oil_status=oil_status(c["effective_weight"], est))
        c["assessment_completeness"] = assess_chicken(c)
        c["assessment_completeness"]["recovered_automatically"] = True
        out["recovered"] += 1
    return out
