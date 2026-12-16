"""
Weight-based market-readiness rules.

A photo can only estimate live weight. It cannot verify age, withdrawal
periods, or food safety, so readiness here means "the estimated weight
reaches the market target and no health issue was flagged". The UI must
keep showing it as an estimate.

One target is used for every chicken: about 1.5 kg, the minimum live weight
usually accepted for chickens raised to roughly 45 days. Actual market weight
varies by breed, sex, feed, and management.
"""

MARKET_TARGET_KG = 1.5
MARKET_TARGET_LABEL = "~45-day chicken"

# Weight methods (services.weight_selection) that are an unvalidated AI visual guess. Such a weight can support an explicitly
# ESTIMATED result ("Likely ready (estimate)" / "Not yet ready (estimate)") but never a plain "Ready": only a measured (scale /
# typed) or calibrated-regression weight keeps the existing "Ready" rule.
UNVALIDATED_WEIGHT_METHODS = ("legacy_visual",)
# Health was not clearly assessed (a legacy record without a screening): the result needs a review. An estimated weight is NOT the reason.
NEEDS_CHECKING_NOTE = "Health could not be checked clearly from the photo. Take a clearer photo before deciding to sell."
ESTIMATE_SUFFIX = " (estimate)"


def _estimated(weight_method) -> bool:
    return weight_method in UNVALIDATED_WEIGHT_METHODS


def _likely_ready(weight: float, target: float, health_note: str) -> dict:
    return {"market_target_kg": target, "market_ready": True, "market_status": "MARKET_LIKELY_READY",
            "market_ready_label": MARKET_LABELS["MARKET_LIKELY_READY"],
            "market_ready_note": (f"About {weight:.1f} kg (estimated from the photo) reaches the {target:g} kg market target for "
                                  f"{MARKET_TARGET_LABEL}s, and {health_note}. Confirm the weight before selling." + PRELIMINARY_NOTE)}


def _needs_checking(base: dict) -> dict:
    return {**base, "market_ready": False, "market_status": "NEEDS_CHECKING",
            "market_ready_label": MARKET_LABELS["NEEDS_CHECKING"], "market_ready_note": NEEDS_CHECKING_NOTE}


def assess_market_readiness(weight_kg, healthy, weight_method=None) -> dict:
    """
    healthy: True (no issue), False (flagged), or None (not clearly assessed).
    Only a confirmed health flag blocks readiness; an inconclusive health
    result does not by itself make a bird unready, but the label stays
    estimate-based.
    """
    target = MARKET_TARGET_KG

    if weight_kg is None:
        return {
            "market_target_kg": target,
            "market_ready": False,
            "market_ready_label": MARKET_LABELS["NEEDS_WEIGHT"],
            "market_ready_note": (
                f"No weight yet. Weigh the chicken and enter it. The market target is "
                f"at least {target:g} kg for {MARKET_TARGET_LABEL}s."
            ),
        }

    weight = float(weight_kg)

    if healthy is False:
        return {
            "market_target_kg": target,
            "market_ready": False,
            "market_ready_label": MARKET_LABELS["NOT_MARKET_READY"],
            "market_ready_note": "A health issue was flagged in this scan.",
        }

    if weight >= target and _estimated(weight_method):
        if healthy is True:
            return _likely_ready(weight, target, "no health issue was flagged")
        return _needs_checking({"market_target_kg": target})        # health not clearly assessed: no result is claimed

    if weight >= target:
        return {
            "market_target_kg": target,
            "market_ready": True,
            "market_ready_label": MARKET_LABELS["MARKET_READY_PRELIMINARY"],
            "market_ready_note": (
                f"{weight:.2f} kg reaches the {target:g} kg market target "
                f"for {MARKET_TARGET_LABEL}s."
            ),
        }

    return {
        "market_target_kg": target,
        "market_ready": False,
        "market_ready_label": MARKET_LABELS["NOT_MARKET_READY"] + (ESTIMATE_SUFFIX if _estimated(weight_method) else ""),
        "market_ready_note": (
            f"{weight:.2f} kg is below the {target:g} kg market target "
            f"for {MARKET_TARGET_LABEL}s."
        ),
    }


# Statuses produced by the health screening engine (services.health_engine).
SCREENING_STATUSES = {
    "NO_VISIBLE_ABNORMALITIES", "POSSIBLE_VISIBLE_ABNORMALITIES", "FURTHER_EXAMINATION_RECOMMENDED",
    "URGENT_VET_ASSESSMENT", "INSUFFICIENT_VISUAL_EVIDENCE", "RESCAN_REQUIRED",
}
from utils.user_messages import MARKET_LABELS, PRELIMINARY_NOTE  # noqa: E402  (wording only; rules stay here)


def decide_market_readiness(weight_kg, screening_status, weight_method=None) -> dict:
    """Deterministic readiness from a validated weight and the rule-based health screening.

    No AI provider ever calls or overrides this. An unresolved suspicion does not disqualify a
    chicken ("Pending Health Review") and a serious one is never ignored. Returns the same keys as
    assess_market_readiness plus ``market_status``.
    """
    target = MARKET_TARGET_KG
    base = {"market_target_kg": target, "market_ready": False}

    def out(status, label, note):
        return {**base, "market_status": status, "market_ready_label": label, "market_ready_note": note}

    if screening_status == "RESCAN_REQUIRED":
        return out("RESCAN_REQUIRED", MARKET_LABELS["RESCAN_REQUIRED"],
                   "We couldn't check this chicken from the photo. Retake it with the whole chicken in view.")
    if screening_status == "URGENT_VET_ASSESSMENT":
        return out("URGENT_EXAMINATION_REQUIRED", MARKET_LABELS["URGENT_EXAMINATION_REQUIRED"],
                   "Serious signs were seen. Have a veterinarian check this chicken before any selling decision.")
    if weight_kg is not None and float(weight_kg) < target:
        return out("NOT_MARKET_READY", MARKET_LABELS["NOT_MARKET_READY"] + (ESTIMATE_SUFFIX if _estimated(weight_method) else ""),
                   f"{float(weight_kg):.2f} kg is below the {target:g} kg market target for {MARKET_TARGET_LABEL}s.")
    if screening_status in ("FURTHER_EXAMINATION_RECOMMENDED", "POSSIBLE_VISIBLE_ABNORMALITIES"):
        return out("PENDING_HEALTH_REVIEW", MARKET_LABELS["PENDING_HEALTH_REVIEW"],
                   "Possible health signs were seen. Check them before deciding to sell.")
    if screening_status == "INSUFFICIENT_VISUAL_EVIDENCE":
        return out("PENDING_ASSESSMENT", MARKET_LABELS["PENDING_ASSESSMENT"],
                   f"The weight meets the {target:g} kg target. A clear health check is also needed before this chicken "
                   f"counts as ready for market.")
    if weight_kg is None:
        return out("PENDING_ASSESSMENT", MARKET_LABELS["NEEDS_WEIGHT"],
                   f"No weight yet. Weigh the chicken and enter it. The market target is at least {target:g} kg for {MARKET_TARGET_LABEL}s.")
    if _estimated(weight_method):
        return _likely_ready(float(weight_kg), target, "no visible health issues were detected")
    return {**base, "market_ready": True, "market_status": "MARKET_READY_PRELIMINARY",
            "market_ready_label": MARKET_LABELS["MARKET_READY_PRELIMINARY"],
            "market_ready_note": (f"{float(weight_kg):.2f} kg reaches the {target:g} kg market target for "
                                  f"{MARKET_TARGET_LABEL}s, and no visible health issues were detected."
                                  + PRELIMINARY_NOTE)}
