"""Farmer-facing wording: codes stay stable, text is plain, no internals leak."""
import re

from schemas.analysis_schema import STATUS_LABELS, ScreeningStatus
from scan_cv.validation import MESSAGES
from services.measurement_status import _REASONS
from utils import user_messages as um
from utils.market_readiness import decide_market_readiness  # noqa: F401  (rules untouched)

DIRECTIONAL = re.compile(r"\b(front|rear|left|right)[ -](view|side|eye|wing|leg)\b", re.I)
TECHNICAL = re.compile(r"traceback|exception|\.onnx|\.json|api[_ ]key|scan_session_id|sqlalchemy|gemini", re.I)


def all_texts():
    yield from um.HEALTH_LABELS.values()
    yield from um.HEALTH_SUMMARIES.values()
    yield from um.HEALTH_REASONS.values()
    yield from um.HEALTH_RECOMMENDATIONS.values()
    yield from um.REGION_TEXT.values()
    yield from um.MARKET_LABELS.values()
    yield from um.SCAN_MESSAGES.values()
    yield from um.ERRORS.values()
    for what, todo in um.WEIGHT_OIL_REASONS.values():
        yield what
        yield todo


def test_every_status_has_a_label_and_codes_are_unchanged():
    assert {s.value for s in ScreeningStatus} == set(um.HEALTH_LABELS)
    assert STATUS_LABELS[ScreeningStatus.NO_VISIBLE_ABNORMALITIES] == "No visible health issues detected"
    assert set(MESSAGES) >= {"READY", "TOO_CLOSE", "TOO_FAR", "COUNT_ONLY", "PARTIALLY_VISIBLE"}
    assert set(_REASONS) == {"DETECTION_NOT_READY", "MODEL_NOT_TRAINED", "CALIBRATION_REQUIRED",
                             "OUTSIDE_TRAINED_RANGE", "WEIGHT_UNAVAILABLE", "OIL_OUT_OF_RANGE", "OIL_MODEL_UNAVAILABLE", "OIL_OUT_OF_EXPERIMENTAL_RANGE", "OIL_INCONSISTENT", "BLURRY", "POOR_LIGHTING", "IMAGE_UNUSABLE", "TOO_CLOSE", "TOO_FAR", "PARTLY_VISIBLE", "OBSTRUCTED"}


def test_required_farmer_phrases():
    assert um.HEALTH_LABELS["INSUFFICIENT_VISUAL_EVIDENCE"] == "Unable to check health clearly"
    assert um.SCAN_MESSAGES["READY"] == "Ready to scan."
    assert um.SCAN_MESSAGES["TOO_CLOSE"] == "Move farther away."
    assert um.WEIGHT_OIL_REASONS["WEIGHT_UNAVAILABLE"][0] == "Chicken weight is needed to estimate oil."
    assert um.ERRORS["invalid_image"] == "Please upload a clear photo of a chicken."
    assert um.MARKET_LABELS["PENDING_ASSESSMENT"] == "Needs further checking"


def test_clean_photo_never_claims_a_chicken_is_healthy():
    text = (um.HEALTH_SUMMARIES["NO_VISIBLE_ABNORMALITIES"] + um.HEALTH_LABELS["NO_VISIBLE_ABNORMALITIES"]).lower()
    assert "cannot confirm" in text
    assert "completely healthy" not in text and "is healthy" not in text.replace("cannot confirm a chicken is healthy", "")


def test_no_directional_labels_or_technical_terms_in_user_text():
    for text in all_texts():
        assert not DIRECTIONAL.search(text), text
        assert not TECHNICAL.search(text), text


def test_market_note_keeps_the_not_a_certificate_caveat():
    assert "not a veterinary or food-safety certificate" in um.PRELIMINARY_NOTE


def test_health_summary_uses_plain_summary_and_stays_short():
    from services.health_engine import summarize_screening
    out = summarize_screening({"summary": um.HEALTH_SUMMARIES["NO_VISIBLE_ABNORMALITIES"], "status_label": "x",
                               "reasons": [um.HEALTH_REASONS["all_clear"]], "possible_conditions": [],
                               "recommendations": []})
    assert out.startswith("The visible parts of the chicken appear normal.") and len(out) < 300
