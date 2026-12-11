"""Recognition: detector + on-device classifier + on-demand vision check, combined by fixed rules."""
import io

import numpy as np
import pytest
from PIL import Image

from scan_cv import pipeline
from scan_cv.recognition import Evidence, local_verdict, settle

ACCEPT = 0.10


def ev(strong=0, weak=0, whole=None, crop=None, top=0.0):
    return Evidence(strong_boxes=strong, weak_boxes=weak, detector_top=top, gate_whole=whole, gate_crop=crop)


# ---- rules -------------------------------------------------------------------------------------
def test_detector_and_classifier_agreeing_is_decided_locally_without_an_ai_request():
    local = local_verdict(ev(strong=1, whole=0.8, crop=0.7, top=0.9), ACCEPT)
    assert local.state == "CONFIRMED"
    assert settle(local, None, asked=False)["ai_needed"] is False


def test_a_confident_box_the_classifier_disagrees_with_is_not_trusted_alone():
    local = local_verdict(ev(strong=1, whole=0.0, crop=0.0, top=0.9), ACCEPT)     # dog, goat, person, egg tray ...
    assert (local.state, local.reason) == ("UNCERTAIN", "detector_only")
    assert settle(local, {"present": False, "count": 0}, asked=True)["verdict"] == "NO_CHICKEN"
    assert settle(local, {"present": True, "count": 1}, asked=True)["verdict"] == "CONFIRMED"      # a dense flock


def test_weak_evidence_is_asked_not_rejected_and_not_accepted():
    for weak_case in (ev(weak=2, whole=0.0), ev(whole=0.6)):                      # weak boxes / classifier only
        local = local_verdict(weak_case, ACCEPT)
        assert (local.state, local.reason) == ("UNCERTAIN", "weak_evidence")
        assert settle(local, {"present": True, "count": 1}, asked=True)["verdict"] == "CONFIRMED"
        assert settle(local, {"present": False, "count": 0}, asked=True)["verdict"] == "NO_CHICKEN"
        assert settle(local, None, asked=True)["verdict"] == "UNCONFIRMED"         # outage: never a guess


def test_no_evidence_at_all_is_no_chicken_without_a_provider_outage_making_it_worse():
    local = local_verdict(ev(whole=0.0), ACCEPT)
    assert local.reason == "no_evidence"
    assert settle(local, None, asked=False)["verdict"] == "NO_CHICKEN"


def test_an_ai_outage_never_makes_recognition_worse_than_the_detector_alone():
    local = local_verdict(ev(strong=3, whole=0.0, top=0.8), ACCEPT)
    out = settle(local, None, asked=True)
    assert out["verdict"] == "CONFIRMED" and out["source"] == "detector_unverified" and out["ai_unavailable"]


def test_without_the_classifier_the_detector_decides_as_before():
    assert local_verdict(ev(strong=2, top=0.9), ACCEPT).state == "CONFIRMED"
    assert local_verdict(ev(), ACCEPT).state == "UNCERTAIN"


# ---- pipeline wiring ---------------------------------------------------------------------------
def _jpeg(color=(120, 140, 90)):
    rng = np.random.default_rng(3)
    base = rng.integers(60, 190, (480, 640, 3), dtype=np.uint8)      # textured: passes the sharpness / lighting checks
    buf = io.BytesIO()
    Image.fromarray(base).save(buf, format="JPEG", quality=92)
    return buf.getvalue()


BOX = {"x1": 200.0, "y1": 120.0, "x2": 440.0, "y2": 380.0, "confidence": 0.9}
WEAK = {"x1": 200.0, "y1": 120.0, "x2": 440.0, "y2": 380.0, "confidence": 0.3}


@pytest.fixture()
def fake(monkeypatch):
    state = {"boxes": [], "whole": 0.0, "crop": None}

    def detect(_image, params):
        return [b for b in state["boxes"] if b["confidence"] >= params.min_confidence]

    monkeypatch.setattr(pipeline, "detect", detect)
    monkeypatch.setattr(pipeline.gate, "chicken_score", lambda _img: state["whole"])
    monkeypatch.setattr(pipeline.gate, "best_crop_score", lambda _img, _b, limit=3: state["crop"])
    monkeypatch.setattr(pipeline, "enhance", lambda image, boxes, params, enhanced: (boxes, {"mode": "standard"}))
    return state


def test_live_frames_never_run_recognition_or_ask_the_vision_model(fake):
    fake["boxes"] = [BOX]
    asked = []
    out = pipeline.analyze(_jpeg(), "single")                                       # no verifier = live
    assert out["recognition"] is None and not asked and out["total_detected"] == 1


def test_agreement_does_not_call_the_vision_model(fake):
    fake.update(boxes=[BOX], whole=0.9, crop=0.9)
    calls = []
    out = pipeline.analyze(_jpeg(), "single", verifier=lambda b: calls.append(1))
    assert not calls and out["recognition"]["source"] == "local" and out["recognition"]["verdict"] == "CONFIRMED"


def test_ai_confirms_a_chicken_the_detector_cannot_box_as_a_whole_photo_region(fake):
    fake.update(boxes=[], whole=0.7, crop=None)                                      # e.g. hen behind slats
    out = pipeline.analyze(_jpeg(), "single", verifier=lambda b: {"present": True, "count": 1})
    assert out["recognition"]["source"] == "ai" and out["accepted"] is True
    d = out["detections"][0]
    assert d["box_source"] == "photo" and d["confidence"] is None and d["validation_status"] == "AI_CONFIRMED"
    assert d["weight"]["weight_kg"] is None and d["weight_eligibility"] == "INELIGIBLE"      # nothing measurable invented
    assert d["features"]["body_length_cm"] is None


def test_ai_saying_no_removes_confident_boxes_and_rejects(fake):
    fake.update(boxes=[BOX], whole=0.0, crop=0.0)                                    # a dog the detector boxed
    out = pipeline.analyze(_jpeg(), "multiple", verifier=lambda b: {"present": False, "count": 0, "other": "dog"})
    assert out["accepted"] is False and out["total_detected"] == 0
    assert out["guidance"]["code"] == "NO_CHICKEN" and out["guidance"]["message"] == "No chicken found. Try another photo."


def test_several_chickens_without_boxes_is_unconfirmed_not_a_guess(fake):
    fake.update(boxes=[], whole=0.5)
    out = pipeline.analyze(_jpeg(), "multiple", verifier=lambda b: {"present": True, "count": 5})
    assert out["accepted"] is False and out["recognition"]["verdict"] == "UNCONFIRMED"
    assert out["guidance"]["code"] == "UNCONFIRMED"


def test_vision_answer_is_never_requested_for_an_unusable_photo(fake):
    fake["boxes"] = []
    blurry = io.BytesIO()
    Image.new("RGB", (640, 480), (128, 128, 128)).save(blurry, format="JPEG")       # flat grey: blurry
    calls = []
    out = pipeline.analyze(blurry.getvalue(), "single", verifier=lambda b: calls.append(1))
    assert not calls and out["guidance"]["code"] == "HOLD_STEADY"


def test_recognition_does_not_depend_on_the_marker_or_weight_model(fake):
    fake.update(boxes=[BOX], whole=0.9, crop=0.9)
    out = pipeline.analyze(_jpeg(), "single", verifier=lambda b: None)
    assert out["recognition"]["verdict"] == "CONFIRMED" and out["calibration"]["available"] is False
    assert out["accepted"] is True                                                    # no marker, no regression model: still scans


# ---- framing wording: a hint about the picture, never a distance ---------------------------------
def test_framing_distinguishes_small_from_large_without_inventing_a_distance(fake):
    small = {"x1": 300.0, "y1": 200.0, "x2": 380.0, "y2": 270.0, "confidence": 0.9}
    huge = {"x1": 8.0, "y1": 8.0, "x2": 632.0, "y2": 472.0, "confidence": 0.9}
    fake.update(whole=0.9, crop=0.9)
    fake["boxes"] = [small]
    near = pipeline.analyze(_jpeg(), "single")["detections"][0]
    fake["boxes"] = [huge]
    far = pipeline.analyze(_jpeg(), "single")["detections"][0]
    assert near["framing"] == "small" and near["message"] == "Move closer."
    assert far["framing"] == "large" and far["message"] == "Move farther away."
    assert "cm" not in near["message"] and "metre" not in near["message"]


# ---- the vision check itself ---------------------------------------------------------------------
def test_verifier_parses_answers_and_ignores_garbage():
    from utils import chicken_verifier as cv
    assert cv._parse('```json\n{"chicken_present": true, "count": 2, "other": "", "clear_enough": true}\n```') == {
        "present": True, "count": 2, "other": "", "clear_enough": True}
    assert cv._parse('{"chicken_present": false, "count": 3, "other": "duck"}')["count"] == 0
    assert cv._parse("not json") is None and cv._parse('{"count": 1}') is None


def test_identical_photos_are_checked_once_and_failures_are_not_cached(monkeypatch):
    from utils import chicken_verifier as cv
    cv._cache.clear()
    cv._limiter.reset()
    answers = iter([None, {"present": True, "count": 1, "other": "", "clear_enough": True}])
    calls = []
    monkeypatch.setattr(cv, "_ask_models", lambda b: (calls.append(1), next(answers))[1])
    monkeypatch.setattr(cv, "_shrink", lambda b: b)
    assert cv.verify_chicken(b"photo-a") is None            # provider down: not remembered
    assert cv.verify_chicken(b"photo-a")["present"] is True
    assert cv.verify_chicken(b"photo-a")["present"] is True  # served from the cache
    assert len(calls) == 2


def test_the_vision_check_is_rate_limited(monkeypatch):
    from utils import chicken_verifier as cv
    cv._cache.clear()
    cv._limiter.reset()
    monkeypatch.setattr(cv, "_ask_models", lambda b: {"present": True, "count": 1, "other": "", "clear_enough": True})
    monkeypatch.setattr(cv, "_shrink", lambda b: b)
    results = [cv.verify_chicken(f"photo-{i}".encode()) for i in range(cv._limiter.max_calls + 5)]
    assert results[0] is not None and results[-1] is None
    cv._limiter.reset()
    cv._cache.clear()
