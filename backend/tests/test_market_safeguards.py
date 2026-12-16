"""Market readiness: the approved rule (about 1.5 kg and no flagged health issue) is unchanged. The only addition is
that an AFFIRMATIVE "ready" may not rest on an unvalidated AI visual weight guess."""
import pytest

from utils.market_readiness import MARKET_TARGET_KG, assess_market_readiness, decide_market_readiness

CLEAR = "NO_VISIBLE_ABNORMALITIES"


def test_the_approved_target_is_unchanged():
    assert MARKET_TARGET_KG == 1.5


@pytest.mark.parametrize("method", ["scale_reading", "user_measured", "calibrated_regression", None])
def test_measured_calibrated_or_unlabelled_weights_keep_the_existing_rule(method):
    out = decide_market_readiness(1.9, CLEAR, method)
    assert out["market_ready"] is True and out["market_status"] == "MARKET_READY_PRELIMINARY"


def test_an_ai_visual_estimate_at_or_over_target_with_no_health_concern_is_likely_ready_never_plain_ready():
    for out in (decide_market_readiness(1.9, CLEAR, "legacy_visual"), assess_market_readiness(1.9, True, "legacy_visual"),
                decide_market_readiness(1.5, CLEAR, "legacy_visual")):
        assert out["market_status"] == "MARKET_LIKELY_READY" and out["market_ready"] is True
        assert out["market_ready_label"] == "Likely ready (estimate)"
        assert "Confirm the weight" in out["market_ready_note"] and "estimated from the photo" in out["market_ready_note"]


def test_an_ai_estimate_under_target_is_not_yet_ready_and_says_estimate():
    for out in (decide_market_readiness(1.2, CLEAR, "legacy_visual"), assess_market_readiness(1.2, True, "legacy_visual")):
        assert out["market_ready"] is False and out["market_ready_label"] == "Not yet ready (estimate)"
    assert decide_market_readiness(1.2, CLEAR, "legacy_visual")["market_status"] == "NOT_MARKET_READY"
    assert decide_market_readiness(1.2, CLEAR, "scale_reading")["market_ready_label"] == "Not yet ready"      # measured: no suffix


def test_an_estimate_with_visible_health_concern_or_unclear_health_is_never_likely_ready():
    for status in ("POSSIBLE_VISIBLE_ABNORMALITIES", "FURTHER_EXAMINATION_RECOMMENDED"):
        out = decide_market_readiness(1.9, status, "legacy_visual")
        assert out["market_ready"] is False and out["market_ready_label"] == "Health check needed"
    assert decide_market_readiness(1.9, "URGENT_VET_ASSESSMENT", "legacy_visual")["market_status"] == "URGENT_EXAMINATION_REQUIRED"
    unclear = decide_market_readiness(1.9, "INSUFFICIENT_VISUAL_EVIDENCE", "legacy_visual")
    assert unclear["market_ready"] is False and unclear["market_status"] == "PENDING_ASSESSMENT"
    assert assess_market_readiness(1.9, None, "legacy_visual")["market_status"] == "NEEDS_CHECKING"   # legacy record, health not assessed
    assert decide_market_readiness(None, CLEAR, "legacy_visual")["market_ready"] is False              # no weight: nothing is invented


def test_unclear_health_never_reads_as_ready_even_with_a_measured_weight():
    out = decide_market_readiness(2.0, "INSUFFICIENT_VISUAL_EVIDENCE", "scale_reading")
    assert out["market_ready"] is False and out["market_status"] == "PENDING_ASSESSMENT"


def test_missing_weight_never_reads_as_ready():
    assert decide_market_readiness(None, CLEAR)["market_ready"] is False
    assert assess_market_readiness(None, True)["market_ready"] is False


def test_a_flagged_health_issue_always_blocks_readiness():
    assert decide_market_readiness(2.5, "URGENT_VET_ASSESSMENT", "scale_reading")["market_ready"] is False
    assert decide_market_readiness(2.5, "POSSIBLE_VISIBLE_ABNORMALITIES", "scale_reading")["market_ready"] is False
    assert assess_market_readiness(2.5, False, "scale_reading")["market_ready"] is False


def test_the_note_never_claims_the_chicken_is_safe_to_sell():
    note = decide_market_readiness(1.9, CLEAR, "scale_reading")["market_ready_note"]
    assert "not a veterinary or food-safety certificate" in note


# ---- final readiness matrix: an AI-estimated weight never disqualifies a chicken by itself ----------------------------------
@pytest.mark.parametrize("weight,status,expected_ready,expected_status", [
    (1.5, CLEAR, True, "MARKET_LIKELY_READY"),                          # healthy at the target
    (1.6, CLEAR, True, "MARKET_LIKELY_READY"),                          # healthy above it
    (1.2, CLEAR, False, "NOT_MARKET_READY"),                            # healthy below it
    (1.9, "POSSIBLE_VISIBLE_ABNORMALITIES", False, "PENDING_HEALTH_REVIEW"),   # visible concern
    (1.9, "URGENT_VET_ASSESSMENT", False, "URGENT_EXAMINATION_REQUIRED"),
    (1.9, "INSUFFICIENT_VISUAL_EVIDENCE", False, "PENDING_ASSESSMENT"),   # unclear health: not ready, needs review
    (None, CLEAR, False, "PENDING_ASSESSMENT"),                         # no weight: nothing invented
])
def test_estimated_weight_readiness_matrix(weight, status, expected_ready, expected_status):
    out = decide_market_readiness(weight, status, "legacy_visual")
    assert out["market_ready"] is expected_ready and out["market_status"] == expected_status


def test_an_estimated_weight_alone_is_never_the_reason_for_review():
    """The legacy path (health not clearly assessed) asks for a review of the HEALTH; it must not blame the estimated weight."""
    out = assess_market_readiness(1.9, None, "legacy_visual")
    assert out["market_status"] == "NEEDS_CHECKING" and out["market_ready"] is False
    assert "weight is an estimate" not in out["market_ready_note"].lower()
    assert "health" in out["market_ready_note"].lower()
