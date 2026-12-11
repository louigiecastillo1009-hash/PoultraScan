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


def assess_market_readiness(weight_kg, healthy) -> dict:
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
            "market_ready_label": "Check weight",
            "market_ready_note": (
                f"Weight estimate unavailable. The market target is "
                f"at least {target:g} kg for {MARKET_TARGET_LABEL}s."
            ),
        }

    weight = float(weight_kg)

    if healthy is False:
        return {
            "market_target_kg": target,
            "market_ready": False,
            "market_ready_label": "Not ready",
            "market_ready_note": "A health issue was flagged in this scan.",
        }

    if weight >= target:
        return {
            "market_target_kg": target,
            "market_ready": True,
            "market_ready_label": "Market ready",
            "market_ready_note": (
                f"{weight:.2f} kg meets the {target:g} kg market target "
                f"for {MARKET_TARGET_LABEL}s."
            ),
        }

    return {
        "market_target_kg": target,
        "market_ready": False,
        "market_ready_label": "Not ready",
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
PRELIMINARY_NOTE = " Preliminary screening only; this is not a veterinary or food-safety certification."


def decide_market_readiness(weight_kg, screening_status) -> dict:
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
        return out("RESCAN_REQUIRED", "Rescan required",
                   "The photo could not be assessed. Retake it with the whole bird visible.")
    if screening_status == "URGENT_VET_ASSESSMENT":
        return out("URGENT_EXAMINATION_REQUIRED", "Urgent examination required",
                   "Visible signs need prompt examination by a veterinarian before any market decision.")
    if weight_kg is not None and float(weight_kg) < target:
        return out("NOT_MARKET_READY", "Not ready",
                   f"{float(weight_kg):.2f} kg is below the {target:g} kg market target for {MARKET_TARGET_LABEL}s.")
    if screening_status in ("FURTHER_EXAMINATION_RECOMMENDED", "POSSIBLE_VISIBLE_ABNORMALITIES"):
        return out("PENDING_HEALTH_REVIEW", "Pending health review",
                   "Possible visible signs have not been resolved. Review them before a market decision.")
    if screening_status == "INSUFFICIENT_VISUAL_EVIDENCE":
        return out("PENDING_ASSESSMENT", "Pending assessment",
                   "There was not enough visible evidence to assess health. Add a clearer photo or another angle.")
    if weight_kg is None:
        return out("PENDING_ASSESSMENT", "Check weight",
                   f"Weight is unavailable. The market target is at least {target:g} kg for {MARKET_TARGET_LABEL}s.")
    return {**base, "market_ready": True, "market_status": "MARKET_READY_PRELIMINARY",
            "market_ready_label": "Market ready",
            "market_ready_note": (f"{float(weight_kg):.2f} kg meets the {target:g} kg market target for "
                                  f"{MARKET_TARGET_LABEL}s; no visible abnormalities in assessed regions."
                                  + PRELIMINARY_NOTE)}
