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


def test_an_ai_visual_guess_over_target_needs_checking_not_ready():
    for out in (decide_market_readiness(1.9, CLEAR, "legacy_visual"), assess_market_readiness(1.9, True, "legacy_visual")):
        assert out["market_ready"] is False
        assert out["market_ready_label"] == "Needs Checking"
        assert "Confirm the weight" in out["market_ready_note"]


def test_an_ai_guess_under_target_is_still_simply_not_ready():
    assert decide_market_readiness(1.2, CLEAR, "legacy_visual")["market_status"] == "NOT_MARKET_READY"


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
