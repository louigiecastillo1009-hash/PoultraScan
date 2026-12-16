"""Group-scan measurement readiness: resolution-aware framing, honest reasons, per-chicken diagnostics.

Real-image evidence for these rules is in docs/GROUP_ASSESSMENT.md; these tests prove the LOGIC only.
"""
import dataclasses
from types import SimpleNamespace

import pytest

from scan_cv.config import ScanParams
from scan_cv.validation import validate_detections
from services import assessment_trace
from services.measurement_status import oil_status, validation_reason_code, weight_status
from utils.user_messages import SCAN_MESSAGES

P = dataclasses.replace(ScanParams(), min_framing_side_px=224.0)      # the waiver is opt-in: enable it explicitly here


def test_the_waiver_is_off_by_default():
    assert ScanParams().min_framing_side_px >= 1e9


def one(width, height, box_w, box_h):
    x1, y1 = (width - box_w) / 2, (height - box_h) / 2
    return validate_detections([{"x1": x1, "y1": y1, "x2": x1 + box_w, "y2": y1 + box_h, "confidence": 0.9}],
                               width, height, {"available": False}, P)[0]


def test_a_small_share_of_a_high_resolution_frame_is_not_too_far_when_the_bird_has_enough_pixels():
    d = one(4000, 3000, 420, 380)             # 1.3% of the frame, but 380 px on its short side
    assert d["area_fraction"] < P.min_box_area_fraction and d["validation_status"] == "READY" and d["valid"]


def test_a_bird_with_few_pixels_is_still_too_far_whatever_the_frame_size():
    d = one(1200, 900, 150, 120)              # 1.7% of the frame AND only 120 px
    assert d["validation_status"] == "INSUFFICIENT_FRAMING" and d["framing"] == "small"


def test_the_pixel_waiver_only_applies_to_the_small_rule_never_to_cut_off_or_overlap():
    d = validate_detections([{"x1": 0.0, "y1": 0.0, "x2": 420.0, "y2": 480.0, "confidence": 0.9}], 4000, 3000, {"available": False}, P)[0]
    assert d["validation_status"] == "PARTIALLY_VISIBLE"                       # touches two borders (a corner): still cut off


def test_the_waiver_is_a_configurable_parameter():
    strict = dataclasses.replace(P, min_framing_side_px=10_000)
    d = validate_detections([{"x1": 1000.0, "y1": 1000.0, "x2": 1420.0, "y2": 1380.0, "confidence": 0.9}], 4000, 3000, {"available": False}, strict)[0]
    assert d["validation_status"] == "INSUFFICIENT_FRAMING"


@pytest.mark.parametrize("status, message, expected", [
    ("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_FAR"], "TOO_FAR"),              # small in the frame: move closer, NOT "partly hidden"
    ("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_CLOSE"], "TOO_CLOSE"),
    ("PARTIALLY_VISIBLE", "x", "PARTLY_VISIBLE"),
    ("OBSTRUCTED", "x", "OBSTRUCTED"),
    ("COUNT_ONLY", "x", "DETECTION_NOT_READY"),
])
def test_the_farmer_sees_the_real_reason_a_chicken_has_no_weight(status, message, expected):
    chicken = SimpleNamespace(validation_status=status, validation_message=message[:255], weight_eligibility="INELIGIBLE",
                              scale_px_per_cm=None)
    assert validation_reason_code(chicken) == expected
    assert weight_status(chicken, None)["reasons"][0]["code"] == expected


def _trace(weight, oil, status="READY", screening=None):
    chicken = SimpleNamespace(validation_status=status, validation_message="", weight_eligibility="ELIGIBLE", scale_px_per_cm=None)
    return assessment_trace.build(chicken, weight, weight_status(chicken, weight), oil_status(weight, oil), oil, screening)


NO_OIL = {"estimated_fat_g": None, "estimated_oil_g": None, "reason": "OIL_OUT_OF_RANGE", "weight_source": "legacy_visual"}


def test_the_trace_explains_a_missing_weight_with_codes_not_farmer_text():
    t = _trace(None, {"estimated_fat_g": None, "estimated_oil_g": None, "reason": "WEIGHT_UNAVAILABLE", "weight_source": None},
               status="INSUFFICIENT_FRAMING", screening={"provider_unavailable": True})
    assert not t["weight_available"] and "VISION_PROVIDER_UNAVAILABLE" in t["reason_codes"] and "WEIGHT_ESTIMATE_UNAVAILABLE" in t["reason_codes"]


def test_a_weight_outside_the_research_range_is_reported_as_fat_oil_range_not_as_a_missing_weight():
    t = _trace(1.3, NO_OIL)
    assert t["weight_available"] and not t["fat_available"] and not t["oil_available"]
    assert "FAT_OIL_OUT_OF_SUPPORTED_RANGE" in t["reason_codes"] and "WEIGHT_ESTIMATE_UNAVAILABLE" not in t["reason_codes"]


def test_a_complete_assessment_has_no_reason_codes():
    t = _trace(2.2, {"estimated_fat_g": 204.0, "estimated_oil_g": 78.5, "reason": None, "weight_source": "legacy_visual"})
    assert t["reason_codes"] == [] and t["fat_available"] and t["oil_available"]


def test_the_trace_carries_no_image_or_credential_fields():
    t = _trace(2.2, {"estimated_fat_g": 1.0, "estimated_oil_g": 1.0, "weight_source": "legacy_visual"})
    assert set(t) == {"validation_status", "weight_available", "fat_available", "oil_available", "weight_source", "reason_codes",
                      "eligibility"}
