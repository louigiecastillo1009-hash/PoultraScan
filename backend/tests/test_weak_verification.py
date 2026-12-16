"""Weak-candidate verification: a below-threshold detector box that nothing explains is checked as a chicken (on-device
classifier only) instead of being discarded silently. The global confidence threshold, NMS, equipment rejection and the
unverified-never-blocks rule are all unchanged.

Software correctness with a stubbed detector and stubbed classifier scores (sockets blocked). Nothing here measures detection
accuracy: see scripts/evaluate_weak_verification.py and the report for the count-level evaluation.
"""
import dataclasses
import io
import os

import cv2
import numpy as np
import pytest

from scan_cv import object_validation as OV
from scan_cv import pipeline
from scan_cv.config import ScanParams, load_params
from scan_cv.validation import LOW_CONFIDENCE, READY, validate_detections

P = ScanParams()
W, H = 1000, 800


def b(x1, y1, x2, y2, conf):
    return {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2), "confidence": conf}


def decision(box, state=OV.VERIFIED_CHICKEN, cid="detection-1"):
    return OV.CandidateDecision(cid, state, "r", "local_classifier", box)


def outcome_with(*decisions):
    o = OV.Outcome()
    o.decisions = list(decisions)
    return o


@pytest.fixture
def image():
    return np.random.default_rng(3).integers(0, 255, (H, W, 3), dtype=np.uint8)


def score_by_x(monkeypatch, table):
    """Stub the on-device classifier: score by the box's left edge, None when unknown (classifier unavailable)."""
    monkeypatch.setattr(OV, "_crop_score", lambda img, box: table.get(int(box["x1"])))


# ---- the function --------------------------------------------------------------------------------------------------------
def test_a_weak_box_the_classifier_recognises_is_verified_flagged_and_no_longer_low_confidence(image, monkeypatch):
    score_by_x(monkeypatch, {700: 0.95})
    out, info = OV.verify_weak(image, outcome_with(decision(b(50, 100, 300, 400, .9))), [b(700, 120, 950, 420, .38)], P)
    assert info["verified"] == 1 and info["not_verified"] == 0 and len(out.accepted) == 2
    box = out.accepted[-1]
    assert box["weak_verified"] is True and box["confidence"] == .38                       # the detector score is not rewritten
    d = validate_detections([box], W, H, {"available": False}, P, group=True)[0]
    assert d["validation_status"] == READY and d["weak_verified"] is True


def test_the_same_low_score_is_still_low_confidence_when_it_was_not_verified(image):
    d = validate_detections([b(700, 120, 950, 420, .38)], W, H, {"available": False}, P, group=True)[0]
    assert d["validation_status"] == LOW_CONFIDENCE and d["weak_verified"] is False


def test_a_weak_box_the_classifier_does_not_recognise_is_never_added_and_is_reported(image, monkeypatch):
    score_by_x(monkeypatch, {700: 0.05})                       # equipment, a shoe, a shadow
    out, info = OV.verify_weak(image, outcome_with(decision(b(50, 100, 300, 400, .9))), [b(700, 120, 950, 420, .38)], P)
    assert info["verified"] == 0 and info["not_verified"] == 1 and len(out.accepted) == 1 and not out.unresolved


def test_an_unavailable_classifier_adds_nothing_and_does_not_block(image, monkeypatch):
    score_by_x(monkeypatch, {})                                # every score is None
    out, info = OV.verify_weak(image, outcome_with(decision(b(50, 100, 300, 400, .9))), [b(700, 120, 950, 420, .38)], P)
    assert len(out.accepted) == 1 and out.unresolved == [] and info["not_verified"] == 1


def test_no_provider_request_is_ever_made_by_this_step(image, monkeypatch):
    score_by_x(monkeypatch, {700: 0.2})
    out, info = OV.verify_weak(image, outcome_with(), [b(700, 120, 950, 420, .38)], P)
    assert out.vision_calls == 0 and out.vision_status == "not_needed"


def test_a_weak_box_on_an_already_accepted_chicken_is_not_counted_twice(image, monkeypatch):
    score_by_x(monkeypatch, {60: 0.99})
    accepted = decision(b(50, 100, 300, 400, .9))
    out, info = OV.verify_weak(image, outcome_with(accepted), [b(60, 110, 290, 395, .4)], P)
    assert info["examined"] == 0 and len(out.accepted) == 1


def test_a_weak_box_on_a_rejected_object_is_not_proposed_again(image, monkeypatch):
    score_by_x(monkeypatch, {600: 0.99})                       # even a generous classifier must not resurrect a rejected stand
    rejected = decision(b(590, 100, 900, 500, .88), state=OV.NOT_CHICKEN, cid="detection-2")
    out, info = OV.verify_weak(image, outcome_with(rejected), [b(600, 110, 880, 480, .4)], P)
    assert info["examined"] == 0 and out.accepted == []


def test_two_weak_boxes_on_one_bird_yield_one_candidate(image, monkeypatch):
    score_by_x(monkeypatch, {700: 0.95, 650: 0.95})
    tight, loose = b(700, 300, 950, 600, .384), b(650, 100, 990, 620, .281)       # the loose box contains the tight one
    out, info = OV.verify_weak(image, outcome_with(), [loose, tight], P)
    assert info["examined"] == 1 and len(out.accepted) == 1 and out.accepted[0]["confidence"] == .384    # best score wins


def test_the_number_of_weak_candidates_examined_is_bounded(image, monkeypatch):
    score_by_x(monkeypatch, {i * 100: 0.95 for i in range(8)})
    weak = [b(i * 100, 100, i * 100 + 80, 300, .3 + i * .01) for i in range(8)]
    out, info = OV.verify_weak(image, outcome_with(), weak, P)
    assert info["examined"] == P.weak_verify_max == 2 and len(out.accepted) == 2


# ---- through the real pipeline (stubbed detector) --------------------------------------------------------------------
def photo():
    rng = np.random.default_rng(5)
    ok, enc = cv2.imencode(".jpg", rng.integers(0, 255, (H, W, 3), dtype=np.uint8))
    return enc.tobytes()


def run(monkeypatch, strong, weak, scores, params=None):
    params = dataclasses.replace(params or P, recovery_enabled=False, segmentation=False)
    everything = strong + weak
    monkeypatch.setattr(pipeline, "detect", lambda img, p: [x for x in everything if x["confidence"] >= p.min_confidence])
    monkeypatch.setattr(OV, "_crop_score", lambda img, box: scores.get(int(box["x1"])))
    calls = []
    r = pipeline.analyze(photo(), "multiple", params=params, verifier=lambda x: None,
                         object_verifier=lambda img, prompt, parse: calls.append(1) or None)
    return r, calls


def test_pipeline_three_birds_the_third_below_threshold_is_recovered_by_verification(monkeypatch):
    strong = [b(50, 200, 300, 500, .93), b(350, 200, 600, 500, .90)]
    r, calls = run(monkeypatch, strong, [b(680, 220, 940, 520, .384)], {50: .99, 350: .99, 680: .97})
    assert r["total_detected"] == r["valid_count"] == 3 and r["accepted"] is True
    third = [d for d in r["detections"] if d["weak_verified"]][0]
    assert third["validation_status"] == READY and third["verification"]["state"] == OV.VERIFIED_CHICKEN
    assert r["count_audit"]["weak_verification"]["verified"] == 1 and r["count_audit"]["original_detected"] == 2
    assert calls == []                                                   # no provider request


def test_pipeline_equipment_like_weak_box_is_not_added_and_the_scan_is_not_blocked(monkeypatch):
    strong = [b(50, 200, 300, 500, .93), b(350, 200, 600, 500, .90)]
    r, _ = run(monkeypatch, strong, [b(680, 220, 940, 520, .52 - .2)], {50: .99, 350: .99, 680: .03})
    assert r["total_detected"] == 2 and r["accepted"] is True and r["guidance"]["code"] == "READY"
    assert r["count_audit"]["weak_verification"]["not_verified"] == 1
    assert r["guidance"].get("notice_code") == "POSSIBLE_MISSED"          # said honestly, never added, never blocking


def test_pipeline_one_chicken_photo_is_valid_and_no_recovery_is_forced(monkeypatch):
    r, _ = run(monkeypatch, [b(300, 200, 650, 600, .9)], [], {300: .99})
    assert r["total_detected"] == 1 and r["count_audit"]["weak_verification"] is None


def test_pipeline_rollback_flag_restores_previous_behaviour(monkeypatch):
    monkeypatch.setenv("SCAN_WEAK_VERIFICATION", "false")
    p = load_params()
    assert p.weak_verification is False
    strong = [b(50, 200, 300, 500, .93), b(350, 200, 600, 500, .90)]
    r, _ = run(monkeypatch, strong, [b(680, 220, 940, 520, .384)], {50: .99, 350: .99, 680: .97}, params=p)
    assert r["total_detected"] == 2 and r["count_audit"]["weak_verification"] is None


def test_pipeline_single_chicken_scan_ignores_weak_fragments(monkeypatch):
    params = dataclasses.replace(P, recovery_enabled=False, segmentation=False)
    monkeypatch.setattr(pipeline, "detect", lambda img, p: [x for x in [b(300, 200, 650, 600, .9), b(700, 220, 900, 500, .38)]
                                                            if x["confidence"] >= p.min_confidence])
    monkeypatch.setattr(OV, "_crop_score", lambda img, box: .97)
    r = pipeline.analyze(photo(), "single", params=params, verifier=lambda x: None, object_verifier=lambda *a: None)
    assert r["total_detected"] == 1


# ---- the developer's photograph (kept in the git-ignored research_local folder; skipped when absent) ------------------------------
REG = os.path.join(os.path.dirname(__file__), "..", "research_local", "regression_photos")
PHOTO = os.path.join(REG, "three_chicken_IMG_20261215_152049.jpg")


@pytest.mark.skipif(not os.path.exists(PHOTO), reason="regression photograph not on this machine")
def test_the_three_chicken_photograph_yields_three_verified_chickens_matching_the_reference_boxes():
    import json
    from services.scan_validation_service import prepare_image
    prepared = prepare_image(open(PHOTO, "rb").read())
    r = pipeline.analyze(prepared, "multiple", params=load_params(), verifier=lambda x: None,
                         object_verifier=lambda img, prompt, parse: None)
    ref = json.load(open(os.path.join(REG, "three_chicken.annotation.json")))
    s = r["image_width"] / ref["image_size_original"][0]
    gt = {n: [v * s for v in bx] for n, bx in ref["chickens"].items()}

    def iou(a, c):
        iw, ih = min(a[2], c[2]) - max(a[0], c[0]), min(a[3], c[3]) - max(a[1], c[1])
        inter = max(0, iw) * max(0, ih)
        return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (c[2] - c[0]) * (c[3] - c[1]) - inter)
    boxes = [[d["bounding_box"]["x"], d["bounding_box"]["y"], d["bounding_box"]["x"] + d["bounding_box"]["width"],
              d["bounding_box"]["y"] + d["bounding_box"]["height"]] for d in r["detections"]]
    assert r["total_detected"] == 3 and r["valid_count"] == 3 and r["accepted"]
    for name, g in gt.items():                                           # evaluation only: every reference chicken is matched once
        assert max(iou(bx, g) for bx in boxes) >= 0.7, name
    assert [d["validation_status"] for d in r["detections"]] == [READY] * 3


# ---- provider failure is never presented as an image problem ---------------------------------------------------------------------
def test_a_provider_outage_is_reported_as_a_verification_problem_not_a_framing_one(monkeypatch):
    strong = [b(50, 200, 300, 500, .93), b(350, 200, 600, 500, .90)]
    r, calls = run(monkeypatch, strong, [], {50: .99, 350: .10})        # one chicken the classifier cannot verify -> needs the provider
    assert calls, "the provider should have been asked"
    assert r["accepted"] is False and r["guidance"]["code"] == "UNVERIFIED_OBJECTS"
    text = (r["guidance"]["message"] + " " + r["guidance"]["upload_message"]).lower()
    assert "closer" not in text and "whole chicken" not in text and "clearer photo" not in text
    assert [d["verification"]["state"] for d in r["detections"]].count(OV.VERIFIED_CHICKEN) == 1   # the verified bird is kept, not discarded


# ---- fields must survive the response schemas (an undeclared field is silently dropped before it reaches the browser) -----------------
def test_prediction_schema_keeps_visibility_detection_basis_and_weight_trace():
    from schemas.ai_prediction_schema import BatchPredictionResponseSchema, ChickenPredictionSchema
    import datetime
    chicken = dict(detected_chicken_id=1, market_ready=False, care_tips="t", model_name="m", model_version="v", processing_time_ms=1,
                   created_at=datetime.datetime(2026, 1, 1), disease="x", confidence=0.5, healthy=None, estimated_weight=None,
                   estimated_oil_ml=None, chicken_image_id=1, image_url="u", ai_prediction_id=1,
                   assessment_status="ASSESSED", assessable=True, severity=None,
                   visibility={"level": "FULL"}, detection_basis="weak_detector_verified", weight_trace={"source": "x"})
    out = ChickenPredictionSchema.model_validate(chicken).model_dump()
    assert out["visibility"] == {"level": "FULL"} and out["detection_basis"] == "weak_detector_verified" and out["weight_trace"] == {"source": "x"}
    batch = BatchPredictionResponseSchema.model_validate({"chickens": [chicken], "total_chickens": 1, "total_weight": 0, "total_oil_ml": 0,
                                                          "market_ready_count": 0, "verified_count": 1})
    assert batch.model_dump()["verified_count"] == 1


def test_detection_schema_keeps_weak_verified_and_visibility():
    from schemas.detection_schema import ChickenDetection
    d = ChickenDetection.model_validate({"tracking_id": 1, "bounding_box": {"x": 1, "y": 1, "width": 2, "height": 2},
                                         "weak_verified": True, "visibility": {"level": "FULL"}}).model_dump()
    assert d["weak_verified"] is True and d["visibility"] == {"level": "FULL"}
