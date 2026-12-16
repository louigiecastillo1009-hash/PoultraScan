"""Final assessment completeness gate (Stage B): may this scan be shown and saved as a SUCCESSFUL scan?

Runs after detection, verification, assessment and the bounded automatic recovery, on the per-chicken results the scan already
produces. It never estimates, never calls a provider and never changes a value: it only decides, per verified chicken, whether the
assessment is complete, and classifies a failure as an IMAGE problem (the farmer can fix it by taking another photo) or a SYSTEM
problem (retry the same photo). It reuses services.assessment_completeness for weight / fat / oil; this module adds only the two
requirements that validator does not enforce: a SUPPORTED health result (Healthy or Not Healthy, not "unclear") and a valid
market-readiness classification.

A chicken is NOT rejected for being underweight, not market ready, having a visible health concern, having an estimated rather than
measured weight, having no scale in the photo, or having a weight in the experimental regression range. Those are assessment
outcomes. Only MISSING evidence fails the gate.

Messages are farmer-facing: no provider names, models, scores or internal terms. `code` and `category` are stable API values.
"""
from __future__ import annotations

from services import assessment_completeness as ac

# Market-readiness statuses (utils.market_readiness) that are a real classification under the business rules.
VALID_MARKET_STATUSES = {"MARKET_READY_PRELIMINARY", "MARKET_LIKELY_READY", "NOT_MARKET_READY", "PENDING_HEALTH_REVIEW",
                         "URGENT_EXAMINATION_REQUIRED"}
# Screening statuses that mean "the photo did not settle the health question".
UNCLEAR_HEALTH = {"INSUFFICIENT_VISUAL_EVIDENCE", "RESCAN_REQUIRED"}

IMAGE, SYSTEM = "image", "system"

# code -> (category, title, message, actions)
REJECTIONS = {
    "PHOTO_NOT_SUITABLE": (IMAGE, "Photo not suitable", "Move closer and make sure the entire chicken is visible.",
                           ["retake", "choose_another"]),
    "PHOTO_BLURRY": (IMAGE, "Photo is blurry", "Take a clearer photo.", ["retake", "choose_another"]),
    "CHICKEN_PARTIALLY_HIDDEN": (IMAGE, "Chicken partially hidden", "Make sure the chicken is clearly visible.",
                                 ["retake", "choose_another"]),
    "ASSESSMENT_INCOMPLETE": (IMAGE, "Assessment incomplete", "Take a clearer photo of the chicken's body.",
                              ["retake", "choose_another"]),
    "SERVICE_UNAVAILABLE": (SYSTEM, "Scan temporarily unavailable", "Please try again.", ["retry"]),
}

_BLUR = {"BLURRY", "POOR_LIGHTING", "IMAGE_UNUSABLE"}
_HIDDEN = {"PARTLY_VISIBLE", "OBSTRUCTED"}
_FRAMING = {"TOO_CLOSE", "TOO_FAR", "INSUFFICIENT_FRAMING", "DETECTION_NOT_READY"}


def _health_ok(chicken: dict) -> bool:
    """Healthy or Not Healthy, supported by the photo. An unclear result, an unassessable chicken or an unavailable provider is not."""
    if chicken.get("assessable") is False:
        return False
    status = chicken.get("screening_status")
    if status is not None:
        return status not in UNCLEAR_HEALTH
    return chicken.get("healthy") is not None


def _market_ok(chicken: dict) -> bool:
    return chicken.get("market_status") in VALID_MARKET_STATUSES


def check_chicken(chicken: dict) -> dict:
    """{"complete", "missing": [...], "state"} for one verified chicken."""
    a = ac.assess_chicken(chicken)
    missing = [m for m in a["missing"] if m != "health"]
    if not _health_ok(chicken):
        missing.append("health")
    if not _market_ok(chicken):
        missing.append("market_readiness")
    return {"complete": not missing, "missing": missing, "state": a["state"]}


def _code_for(failures: list[dict], chickens: list[dict]) -> str:
    codes: set[str] = set()
    for f in failures:
        codes |= ac._codes(chickens[f["index"]]) if f["index"] is not None else set()
    if codes & _BLUR:
        return "PHOTO_BLURRY"
    if codes & _HIDDEN:
        return "CHICKEN_PARTIALLY_HIDDEN"
    if codes & _FRAMING:
        return "PHOTO_NOT_SUITABLE"
    return "ASSESSMENT_INCOMPLETE"


def enabled() -> bool:
    """SCAN_COMPLETENESS_GATE=false is an operational kill switch only (default ON)."""
    import os
    return os.getenv("SCAN_COMPLETENESS_GATE", "true").lower() not in ("0", "false", "no", "off")


def evaluate(chickens: list[dict], skipped: list[dict] | None = None, provider_failed: bool = False) -> dict:
    """The whole-scan verdict. Never drops an unassessable chicken to make the rest look complete: any verified chicken that
    is incomplete fails the scan. `provider_failed` = the analysis service itself failed (quota, timeout, outage, bad answer)."""
    skipped = skipped or []
    if not enabled():
        return {"complete": True, "failures": [], "category": None, "code": None}
    failures = []
    for i, c in enumerate(chickens):
        r = check_chicken(c)
        if not r["complete"]:
            failures.append({"index": i, "tracking_id": c.get("tracking_id"), "missing": r["missing"], "state": r["state"]})
    for s in skipped:                         # a verified chicken whose assessment crashed internally: a system failure
        failures.append({"index": None, "tracking_id": s.get("tracking_id"), "missing": ["assessment"], "state": "system_error"})
    if not chickens and not skipped:
        failures.append({"index": None, "tracking_id": None, "missing": ["assessment"], "state": "no_results"})
    if not failures:
        return {"complete": True, "failures": [], "category": None, "code": None}
    system = provider_failed or bool(skipped) or any(f["state"] == ac.PROVIDER_UNAVAILABLE for f in failures)
    code = "SERVICE_UNAVAILABLE" if system else _code_for(failures, chickens)
    return {"complete": False, "failures": failures, "category": REJECTIONS[code][0], "code": code}


def rejection_payload(code: str) -> dict:
    """What the API returns (and the UI renders) for a rejected scan. Farmer-safe text only."""
    category, title, message, actions = REJECTIONS[code]
    return {"code": code, "category": category, "title": title, "detail": message, "actions": actions,
            "retryable": category == SYSTEM}


class AssessmentRejected(Exception):
    """Raised by AIPredictionService.predict when the final gate fails. Mapped to an HTTP response in main.py."""

    def __init__(self, code: str, failures: list[dict] | None = None):
        super().__init__(code)
        self.code = code
        self.payload = rejection_payload(code)
        self.failures = failures or []
        # SYSTEM failures are 503 (retry the same photo); IMAGE failures are 422 (take another photo).
        self.status_code = 503 if self.payload["category"] == SYSTEM else 422
