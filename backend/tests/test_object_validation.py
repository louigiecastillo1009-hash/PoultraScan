"""Chicken Object Validator: per-candidate verification, false-positive removal, missed-chicken recovery, provider
failure handling and persistence safeguards.

These tests FAKE the box detector, the on-device classifier and the vision model, so they prove the application LOGIC
(states, limits, bounded calls, schema checks, "failure is not a verdict"). They say nothing about real detection
accuracy: see scripts/evaluate_object_validation.py and docs/OBJECT_VALIDATION.md for what was measured on real images.
"""
import dataclasses
import json

import cv2
import numpy as np
import pytest

from scan_cv import detector, object_validation as ov, pipeline
from scan_cv.config import ScanParams
from scan_cv.object_validation import NOT_CHICKEN, UNCERTAIN_OBJECT, VERIFIED_CHICKEN

W, H = 1000, 800
IMG = np.random.default_rng(3).integers(90, 190, (H, W, 3), dtype=np.uint8)
DATA = cv2.imencode(".jpg", IMG, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()
P = dataclasses.replace(ScanParams(), segmentation=False, recovery_enabled=False)


def box(x1, y1, x2, y2, c=0.9, **extra):
    return {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2), "confidence": c, **extra}


def grid(n, conf=0.9):
    out = []
    for i in range(n):
        col, row = i % 4, i // 4
        x, y = 40 + col * 240, 60 + row * 360
        out.append(box(x, y, x + 200, y + 300, conf))
    return out


class Vision:
    """Scripted vision model. Each call pops one reply (JSON-able, str, callable(prompt) or None = provider failed)
    and pushes it through the REAL `parse`, exactly as the provider chain would."""

    def __init__(self, *script):
        self.script, self.calls = list(script), []

    def __call__(self, image, prompt, parse):
        assert isinstance(image, bytes) and cv2.imdecode(np.frombuffer(image, np.uint8), 1) is not None
        self.calls.append(prompt)
        reply = self.script.pop(0) if self.script else None
        if callable(reply):
            reply = reply(prompt)
        if reply is None:
            return None
        return parse(reply if isinstance(reply, str) else json.dumps(reply))


def reply(classes: dict, missed=False, requires=None):
    return {"candidates": [{"candidate_id": k, "classification": v, "reason": "test"} for k, v in classes.items()],
            "potential_missed_chickens": missed, "requires_recovery": missed if requires is None else requires}


@pytest.fixture
def local_scores(monkeypatch):
    """On-device classifier stub: {box x1: score}; boxes not listed are 'unknown' (None)."""
    scores = {}
    monkeypatch.setattr(ov, "_crop_score", lambda image, b: scores.get(round(b["x1"])))
    return scores


# ------------------------------------------------------------------------------------ strict response schema
IDS = ["detection-1", "detection-2"]


def test_valid_answer_gives_one_verdict_per_expected_id():
    parsed = ov.parse_response(json.dumps(reply({"detection-1": "chicken", "detection-2": "not_chicken"})), IDS)
    assert parsed.verdicts["detection-1"].classification == "chicken"
    assert parsed.verdicts["detection-2"].classification == "not_chicken" and not parsed.missed_suspected


@pytest.mark.parametrize("raw", ["not json at all", "[1, 2]", "{}", '{"candidates": "x"}',
                                 '{"candidates": [{"candidate_id": "detection-1", "classification": "maybe"}]}',
                                 '{"candidates": [{"classification": "chicken"}]}'])
def test_malformed_answers_are_unusable(raw):
    assert ov.parse_response(raw, IDS) is None


def test_code_fences_and_extra_keys_are_tolerated_but_validated():
    raw = "```json\n" + json.dumps({**reply({"detection-1": "chicken", "detection-2": "chicken"}), "bounding_box": [1, 2]}) + "\n```"
    assert ov.parse_response(raw, IDS).verdicts["detection-2"].classification == "chicken"


def test_unexpected_ids_are_ignored_and_missing_ids_are_uncertain():
    parsed = ov.parse_response(json.dumps(reply({"detection-1": "chicken", "detection-9": "chicken"})), IDS)
    assert set(parsed.verdicts) == set(IDS)                                   # a model cannot add a candidate
    assert parsed.verdicts["detection-2"].classification == "uncertain"       # silence is not agreement
    assert "unexpected_id" in parsed.issues and "missing_id" in parsed.issues


def test_conflicting_duplicate_answers_are_uncertain_not_last_wins():
    raw = {"candidates": [{"candidate_id": "detection-1", "classification": "chicken"},
                          {"candidate_id": "detection-1", "classification": "not_chicken"},
                          {"candidate_id": "detection-2", "classification": "chicken"}]}
    parsed = ov.parse_response(json.dumps(raw), IDS)
    assert parsed.verdicts["detection-1"].classification == "uncertain" and "duplicate_id" in parsed.issues


def test_inconsistent_missed_flags_are_treated_as_possibly_missed():
    parsed = ov.parse_response(json.dumps(reply({"detection-1": "chicken", "detection-2": "chicken"}, missed=False, requires=True)), IDS)
    assert parsed.missed_suspected and "inconsistent_missed_flags" in parsed.issues


# ------------------------------------------------------------------------------------ local screen
def test_malformed_and_duplicate_boxes_are_dropped_but_overlapping_chickens_are_kept():
    boxes = [box(100, 100, 300, 400, 0.9), box(101, 101, 301, 401, 0.8),            # same bird twice (IoU ~0.98)
             box(220, 100, 420, 400, 0.85),                                          # genuine neighbour, ~25% overlap
             box(500, 500, 500, 600), box(float("nan"), 0, 10, 10), {"x1": 1}]
    for i, b in enumerate(boxes):
        b["candidate_id"] = f"detection-{i + 1}"
    kept, dropped = ov.local_screen(boxes, W, H, P)
    assert len(kept) == 2 and {d["reason"] for d in dropped} == {"duplicate_box", "invalid_box"} and len(dropped) == 4


def test_two_heavily_overlapping_real_chickens_are_not_merged():
    a, b = box(100, 100, 400, 400, 0.9), box(200, 120, 500, 420, 0.85)            # IoU ~0.5: huddled birds
    kept, dropped = ov.local_screen([a, b], W, H, P)
    assert len(kept) == 2 and not dropped


# ------------------------------------------------------------------------------------ validator states
def test_a_confident_local_classifier_verifies_without_any_api_call(local_scores):
    local_scores.update({40: 0.95, 280: 0.9})
    vision = Vision()
    out = ov.validate(IMG, grid(2), P, vision)
    assert [d.state for d in out.decisions] == [VERIFIED_CHICKEN] * 2 and not vision.calls
    assert out.vision_status == "not_needed" and {d.source for d in out.decisions} == {"local_classifier"}


def test_equipment_is_rejected_and_chickens_verified_in_one_batched_request(local_scores):
    boxes = grid(3)                                                                 # detection-1 is the "stand"
    boxes[0]["confidence"] = 0.7                                                    # below the contested-rejection level
    vision = Vision(reply({"detection-1": "not_chicken", "detection-2": "chicken", "detection-3": "chicken"}))
    out = ov.validate(IMG, boxes, P, vision)
    states = {d.candidate_id: d.state for d in out.decisions}
    assert states == {"detection-1": NOT_CHICKEN, "detection-2": VERIFIED_CHICKEN, "detection-3": VERIFIED_CHICKEN}
    assert len(vision.calls) == 1 and out.vision_calls == 1                          # batched, not one call per box
    assert [b["candidate_id"] for b in out.accepted] == ["detection-2", "detection-3"]
    assert "detection-1" in vision.calls[0] and "equipment" in vision.calls[0].lower()


def test_high_detector_confidence_does_not_override_a_visual_rejection(local_scores):
    stand = box(40, 60, 240, 360, 0.97)
    vision = Vision(reply({"detection-1": "not_chicken"}), reply({"detection-1": "not_chicken"}))
    out = ov.validate(IMG, [stand], P, vision)
    assert out.decisions[0].state == NOT_CHICKEN and len(vision.calls) == 2           # one contested-rejection second look


def test_a_contested_rejection_that_the_second_look_disputes_becomes_uncertain(local_scores):
    vision = Vision(reply({"detection-1": "not_chicken"}), reply({"detection-1": "chicken"}))
    out = ov.validate(IMG, [box(40, 60, 240, 360, 0.97)], P, vision)
    assert out.decisions[0].state == UNCERTAIN_OBJECT                                 # not silently dropped, not accepted


def test_uncertain_candidate_gets_a_wider_context_second_look(local_scores):
    vision = Vision(reply({"detection-1": "uncertain"}), reply({"detection-1": "chicken"}))
    out = ov.validate(IMG, [box(40, 60, 240, 360, 0.6)], P, vision)
    assert out.decisions[0].state == VERIFIED_CHICKEN and out.decisions[0].source == "vision_recheck"
    assert len(vision.calls) == 2


def test_unresolved_uncertainty_stays_uncertain_and_is_bounded(local_scores):
    boxes = grid(6, conf=0.6)
    vision = Vision(reply({f"detection-{i}": "uncertain" for i in range(1, 7)}), *[reply({}) for _ in range(10)])
    out = ov.validate(IMG, boxes, P, vision)
    assert all(d.state == UNCERTAIN_OBJECT for d in out.decisions)
    assert len(vision.calls) == 1 + P.object_recheck_max                              # never an unbounded loop


@pytest.mark.parametrize("ask", [lambda *a: None, None], ids=["provider-failed", "no-provider"])
def test_provider_failure_is_neither_verification_nor_rejection(local_scores, ask):
    out = ov.validate(IMG, grid(3), P, ask)
    assert {d.state for d in out.decisions} == {UNCERTAIN_OBJECT}
    assert {d.source for d in out.decisions} == {"provider_unavailable"} and out.vision_status == "unavailable"
    assert all(d.recovery_eligible for d in out.decisions)


def test_locally_verified_chickens_survive_a_provider_outage(local_scores):
    local_scores[40] = 0.9
    out = ov.validate(IMG, grid(2), P, lambda *a: None)
    assert [d.state for d in out.decisions] == [VERIFIED_CHICKEN, UNCERTAIN_OBJECT]


def test_over_the_limit_locally_spends_no_api_request(local_scores):
    boxes = [box(10 + i * 120, 60, 110 + i * 120, 300) for i in range(8)]       # distinct x1, so the stub can tell them apart
    local_scores.update({round(b["x1"]): 0.9 for b in boxes[:7]})
    vision = Vision()
    out = ov.validate(IMG, boxes, P, vision)
    assert not vision.calls and len(out.of(VERIFIED_CHICKEN)) == 7 and out.vision_status == "skipped"


def test_candidates_beyond_the_batch_cap_are_unresolved_not_dropped(local_scores):
    params = dataclasses.replace(P, object_batch_max=2)
    vision = Vision(reply({"detection-1": "chicken", "detection-2": "chicken"}))
    out = ov.validate(IMG, grid(3), params, vision)
    assert len(out.of(VERIFIED_CHICKEN)) == 2 and len(out.unresolved) == 1


def test_annotated_image_marks_judged_and_context_boxes():
    jpg = ov.annotate(IMG, [box(40, 60, 240, 360, candidate_id="detection-4")], [box(300, 60, 500, 360, candidate_id="detection-1")])
    decoded = cv2.imdecode(np.frombuffer(jpg, np.uint8), 1)
    assert decoded.shape[1] <= ov.MAX_PROMPT_IMAGE_SIDE and decoded.shape[0] <= ov.MAX_PROMPT_IMAGE_SIDE


# ------------------------------------------------------------------------------------ pipeline
@pytest.fixture
def scene(monkeypatch, local_scores):
    def install(boxes, whole_photo=None):
        monkeypatch.setattr(pipeline, "detect", lambda image, params: [dict(b) for b in boxes])
        monkeypatch.setattr(pipeline, "enhance", lambda im, bx, p, e: (bx, {"mode": "standard", "tiles": 0, "reason": None}))
        monkeypatch.setattr(pipeline.gate, "chicken_score", lambda *_: None)
        monkeypatch.setattr(pipeline.gate, "best_crop_score", lambda *_: None)
        monkeypatch.setattr(pipeline.gate, "available", lambda: False)
        return whole_photo or (lambda image_bytes: {"present": False, "count": 0, "other": "", "clear_enough": True})
    return install


def run(boxes, vision, scene, mode="multiple", whole=None, params=P):
    verifier = scene(boxes, whole)
    return pipeline.analyze(DATA, mode, params, verifier=verifier, object_verifier=vision)


def test_the_equipment_stand_regression_three_chickens_and_a_stand(scene):
    """The reported failure: equipment became 'Chicken 1', got an Unclear result and was saved. It must be rejected
    before any assessment, the survivors renumbered 1..3, and the count taken from the accepted set only."""
    boxes = grid(4)                                  # detection-1 (highest confidence, listed first) is the stand
    boxes[0]["confidence"] = 0.97
    vision = Vision(reply({"detection-1": "not_chicken", "detection-2": "chicken", "detection-3": "chicken",
                           "detection-4": "chicken"}), reply({"detection-1": "not_chicken"}))
    result = run(boxes, vision, scene)
    assert result["accepted"] is True and result["total_detected"] == 3 and len(result["detections"]) == 3
    assert [d["detection_id"] for d in result["detections"]] == [1, 2, 3]                       # no gaps
    assert "detection-1" not in {d["candidate_id"] for d in result["detections"]}               # stand is gone
    assert all(d["verification"]["state"] == VERIFIED_CHICKEN for d in result["detections"])
    assert result["object_validation"]["rejected"] == 1 and result["count_audit"]["object_validation"]["rejected"] == 1
    assert result["recognition"]["source"] == "object_validation"


def test_equipment_only_photo_is_not_a_chicken_scan(scene):
    vision = Vision(reply({"detection-1": "not_chicken"}), reply({"detection-1": "not_chicken"}))
    result = run([box(300, 200, 600, 500, 0.95)], vision, scene)
    assert result["accepted"] is False and result["total_detected"] == 0 and result["detections"] == []
    assert result["guidance"]["code"] == "NO_CHICKEN" and result["recognition"]["verdict"] == "NO_CHICKEN"


def test_single_scan_rejects_the_stand_instead_of_assessing_it(scene):
    vision = Vision(reply({"detection-1": "not_chicken"}), reply({"detection-1": "not_chicken"}))
    result = run([box(300, 200, 600, 500, 0.95)], vision, scene, mode="single")
    assert result["accepted"] is False and result["detections"] == []


def test_six_chickens_and_one_false_positive_is_a_valid_scan_not_seven(scene):
    boxes = grid(7)
    boxes[0]["confidence"] = 0.95
    answers = {f"detection-{i}": "chicken" for i in range(1, 8)} | {"detection-1": "not_chicken"}
    result = run(boxes, Vision(reply(answers), reply({"detection-1": "not_chicken"})), scene)
    assert result["group_limit"] == {"max": 6, "detected": 6, "exceeded": False}
    assert result["accepted"] is True and result["total_detected"] == 6


def test_seven_verified_chickens_request_a_smaller_group_and_nothing_is_truncated(scene):
    result = run(grid(7), Vision(reply({f"detection-{i}": "chicken" for i in range(1, 8)})), scene)
    assert result["accepted"] is False and result["total_detected"] == 7 and len(result["detections"]) == 7
    assert result["guidance"]["code"] == "TOO_MANY_CHICKENS" and result["group_limit"]["exceeded"] is True


def test_five_verified_and_one_uncertain_is_not_finalised(scene):
    answers = {f"detection-{i}": "chicken" for i in range(1, 6)} | {"detection-6": "uncertain"}
    result = run(grid(6), Vision(reply(answers), reply({"detection-6": "uncertain"})), scene)
    assert result["accepted"] is False and result["guidance"]["code"] == "UNVERIFIED_OBJECTS"
    assert result["object_validation"]["unresolved"] == 1 and result["total_detected"] == 5
    assert result["guidance"]["message"] == "Unable to verify all chickens. Please scan again."


def test_provider_outage_never_silently_accepts_or_rejects_the_candidates(scene):
    result = run(grid(3), Vision(None), scene)
    assert result["accepted"] is False and result["guidance"]["code"] == "UNVERIFIED_OBJECTS"
    assert result["object_validation"]["vision_status"] == "unavailable" and result["total_detected"] == 0
    assert result["recognition"]["verdict"] != "NO_CHICKEN"                              # "could not check" is not "no chicken"


def test_malformed_provider_answer_behaves_like_an_outage(scene):
    result = run(grid(2), Vision("I think they are chickens!"), scene)
    assert result["accepted"] is False and result["guidance"]["code"] == "UNVERIFIED_OBJECTS"


def test_a_verified_chicken_keeps_its_identity_when_it_cannot_be_measured(scene):
    """Object identity, measurement readiness and health are independent: a tiny but real chicken is still a chicken."""
    small = [box(40, 60, 90, 100, 0.9)]
    result = run(small, Vision(reply({"detection-1": "chicken"})), scene)
    d = result["detections"][0]
    assert d["verification"]["state"] == VERIFIED_CHICKEN and d["valid"] is False and d["count_only"] is True
    assert d["weight"]["weight_kg"] is None and d["weight_eligibility"] == "INELIGIBLE"
    assert result["total_detected"] == 1


def test_duplicate_boxes_become_one_chicken_and_overlapping_neighbours_stay_two(scene):
    boxes = [box(100, 100, 300, 400, 0.9), box(101, 101, 301, 401, 0.85), box(220, 120, 420, 420, 0.8)]
    result = run(boxes, Vision(reply({"detection-1": "chicken", "detection-3": "chicken"})), scene)
    assert result["total_detected"] == 2 and len({d["candidate_id"] for d in result["detections"]}) == 2


def test_live_frames_are_untouched_boxes_stay_provisional(scene):
    verifier = scene(grid(3), None)
    live = pipeline.analyze(DATA, "multiple", P)                                         # no verifier, no object_verifier
    assert live["total_detected"] == 3 and live["object_validation"] == {"active": False}
    assert all(d["verification"] is None for d in live["detections"])


def test_validation_can_be_switched_off_for_rollback(scene):
    verifier = scene(grid(2), None)
    off = dataclasses.replace(P, object_validation=False)
    vision = Vision()
    result = pipeline.analyze(DATA, "multiple", off, verifier=lambda b: {"present": True, "count": 2, "other": "", "clear_enough": True},
                              object_verifier=vision)
    assert not vision.calls and result["object_validation"] == {"active": False}


# ------------------------------------------------------------------------------------ missed-chicken recovery
def test_vision_suspected_missed_chickens_trigger_bounded_detector_recovery(scene, monkeypatch):
    params = dataclasses.replace(P, recovery_enabled=True)
    stand, chicken_a = box(40, 60, 240, 360, 0.95), box(300, 60, 500, 360, 0.9)
    found = box(600, 400, 800, 700, 0.8)                                                  # the detector's own tiled pass
    monkeypatch.setattr(detector, "detect_tiled", lambda image, p: ([dict(found), dict(stand)], {"tiles": 4, "timed_out": False, "refused": False}))
    monkeypatch.setattr(detector, "merge_boxes", lambda bx, p: sorted(bx, key=lambda b: -b["confidence"]))
    vision = Vision(reply({"detection-1": "not_chicken", "detection-2": "chicken"}, missed=True),
                    reply({"detection-1": "not_chicken"}),                                 # contested-rejection second look
                    reply({"detection-3": "chicken"}))                                     # ONLY the recovered box is asked about
    result = run([stand, chicken_a], vision, scene, params=params)
    assert result["total_detected"] == 2 and result["accepted"] is True
    assert vision.calls[-1].rstrip().endswith("Judge only these red boxes: detection-3.")
    recovery_info = result["object_validation"]["recovery"]
    assert recovery_info["triggered"] and recovery_info["new_candidates"] == 1 and recovery_info["validated_new"] == 1
    assert len(vision.calls) == 3                                                          # bounded: batch + recheck + new box


def test_a_recovered_box_that_is_not_a_chicken_is_rejected_not_counted(scene, monkeypatch):
    params = dataclasses.replace(P, recovery_enabled=True)
    monkeypatch.setattr(detector, "detect_tiled", lambda image, p: ([box(600, 400, 800, 700, 0.8)], {"tiles": 4, "timed_out": False, "refused": False}))
    monkeypatch.setattr(detector, "merge_boxes", lambda bx, p: sorted(bx, key=lambda b: -b["confidence"]))
    vision = Vision(reply({"detection-1": "chicken"}, missed=True), reply({"detection-2": "not_chicken"}))
    result = run([box(300, 60, 500, 360, 0.9)], vision, scene, params=params)
    assert result["total_detected"] == 1 and result["object_validation"]["rejected"] == 1


def test_the_vision_model_cannot_invent_a_chicken(scene):
    """It may say 'a chicken is missing' but never supplies a box or a count: with recovery finding nothing the scan
    carries a notice and the count stays what was actually verified."""
    result = run(grid(2), Vision(reply({"detection-1": "chicken", "detection-2": "chicken"}, missed=True)), scene)
    assert result["total_detected"] == 2
    assert result["guidance"].get("notice_code") == "POSSIBLE_MISSED"


# ------------------------------------------------------------------------------------ service wiring + persistence
def test_final_photos_always_pass_the_object_verifier(monkeypatch):
    from services import scan_validation_service as svc
    seen = {}

    def fake_analyze(jpeg, mode, **kwargs):
        seen.update(kwargs)
        return {}

    monkeypatch.setattr(svc, "analyze", fake_analyze)
    svc.validate_image(DATA, "multiple", final=True)
    assert seen["object_verifier"] is svc._object_check and seen["verifier"] is svc._vision_check
    svc.validate_image(DATA, "multiple", final=False)
    assert seen["object_verifier"] is None                                                # live frames stay provisional


def test_persistence_guard_refuses_anything_not_verified():
    from services.detection_service import DetectionService
    from utils.gemini_image_counter import ImageQualityError
    ok = {"object_validation": {"active": True}, "total_detected": 1,
          "detections": [{"verification": {"state": VERIFIED_CHICKEN}}]}
    DetectionService._require_verified(ok)
    for bad in ({"object_validation": {"active": True}, "total_detected": 1, "detections": [{"verification": None}]},
                {"object_validation": {"active": True}, "total_detected": 1,
                 "detections": [{"verification": {"state": UNCERTAIN_OBJECT}}]},
                {"object_validation": {"active": True}, "total_detected": 2,
                 "detections": [{"verification": {"state": VERIFIED_CHICKEN}}]}):
        with pytest.raises(ImageQualityError):
            DetectionService._require_verified(bad)
    DetectionService._require_verified({"object_validation": {"active": False}, "detections": [{"verification": None}]})


@pytest.fixture
def db(tmp_path, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from database.base import Base
    from models.user import User  # noqa: F401  (register FK targets)
    from models.farm import Farm  # noqa: F401
    from models.scan_session import ScanSession, ScanType
    monkeypatch.setattr("utils.image_storage.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setenv("SCAN_SEGMENTATION", "false")
    monkeypatch.setenv("SCAN_RECOVERY_ENABLED", "false")
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        session.commit()
        yield session


def _install(monkeypatch, boxes, vision):
    from services import detection_service as ds
    monkeypatch.setattr(pipeline, "detect", lambda image, params: [dict(b) for b in boxes])
    monkeypatch.setattr(pipeline, "enhance", lambda im, bx, p, e: (bx, {"mode": "standard", "tiles": 0, "reason": None}))
    monkeypatch.setattr(pipeline.gate, "available", lambda: False)
    monkeypatch.setattr(pipeline.gate, "chicken_score", lambda *_: None)
    monkeypatch.setattr(pipeline.gate, "best_crop_score", lambda *_: None)
    monkeypatch.setattr(ov, "_crop_score", lambda image, b: None)
    monkeypatch.setattr(ds, "_vision_check", lambda b: {"present": False, "count": 0, "other": "", "clear_enough": True})
    monkeypatch.setattr(ds, "_object_check", vision)


def test_rejected_equipment_never_becomes_a_saved_chicken_and_counts_agree(db, monkeypatch):
    from models.detected_chicken import DetectedChicken
    from models.scan_photo import ScanPhoto
    from services.detection_service import DetectionService
    boxes = grid(4)
    boxes[0]["confidence"] = 0.97                                                          # the stand
    vision = Vision(reply({"detection-1": "not_chicken", "detection-2": "chicken", "detection-3": "chicken",
                           "detection-4": "chicken"}), reply({"detection-1": "not_chicken"}))
    _install(monkeypatch, boxes, vision)
    result = DetectionService.detect_and_count(db, 1, DATA, "FRONT", mode="multiple")
    rows = db.query(DetectedChicken).order_by(DetectedChicken.tracking_id).all()
    assert result["total_chickens"] == 3 == len(rows) == len(result["detections"])          # shown = saved = counted
    assert [r.tracking_id for r in rows] == [1, 2, 3]
    stand_x = (40 + 240 / 2 * 0) + 100                                                     # the stand's centre x (box x 40..240)
    assert all(abs(r.bounding_box_x - stand_x) > 1 for r in rows)                           # nothing stored at the stand
    audit = json.loads(db.query(ScanPhoto).one().detection_audit)
    assert audit["object_validation"]["rejected"] == 1                                      # kept as diagnostics only
    assert result["count_audit"]["object_validation"]["verified"] == 3


def test_an_unverifiable_scan_saves_nothing(db, monkeypatch):
    from models.detected_chicken import DetectedChicken
    from models.scan_photo import ScanPhoto
    from services.detection_service import DetectionService
    from utils.gemini_image_counter import ImageQualityError
    _install(monkeypatch, grid(3), Vision(None))
    with pytest.raises(ImageQualityError) as err:
        DetectionService.detect_and_count(db, 1, DATA, "FRONT", mode="multiple")
    assert "Unable to verify all chickens" in str(err.value)
    assert db.query(DetectedChicken).count() == 0 and db.query(ScanPhoto).count() == 0


def test_a_valid_scan_still_saves_automatically_and_resubmission_does_not_duplicate(db, monkeypatch):
    from models.detected_chicken import DetectedChicken
    from services.detection_service import DetectionService
    answers = reply({"detection-1": "chicken", "detection-2": "chicken"})
    _install(monkeypatch, grid(2), Vision(answers, answers))
    DetectionService.detect_and_count(db, 1, DATA, "FRONT", mode="multiple")
    DetectionService.detect_and_count(db, 1, DATA, "FRONT", mode="multiple")
    assert db.query(DetectedChicken).count() == 2


# ------------------------------------------------------------------------------------ pictures of chickens are not chickens
def _verdict(classification, reason, **extra):
    return json.dumps({"candidates": [{"candidate_id": "detection-1", "classification": classification, "reason": reason, **extra}],
                       "potential_missed_chickens": False, "requires_recovery": False})


@pytest.mark.parametrize("reason", ["Illustration of a complete rooster.", "Turkey illustration, not a chicken.",
                                    "Small toy chicken on shelf", "Printed drawing of a hen", "Painting of brown hens"])
def test_a_chicken_verdict_whose_own_reason_names_a_depiction_is_rejected(reason):
    parsed = ov.parse_response(_verdict("chicken", reason), ["detection-1"])
    assert parsed.verdicts["detection-1"].classification == "not_chicken" and "depiction_rejected" in parsed.issues


def test_the_models_depiction_flag_overrides_a_chicken_classification():
    parsed = ov.parse_response(_verdict("chicken", "Brown hen standing", depiction=True), ["detection-1"])
    assert parsed.verdicts["detection-1"].classification == "not_chicken"


@pytest.mark.parametrize("reason", ["White pigeon, not a chicken.", "Bird isn't a chicken", "This is not a real chicken"])
def test_a_self_contradicting_chicken_verdict_is_uncertain_not_verified(reason):
    parsed = ov.parse_response(_verdict("chicken", reason), ["detection-1"])
    assert parsed.verdicts["detection-1"].classification == "uncertain" and "contradictory_answer" in parsed.issues


@pytest.mark.parametrize("reason", ["Brown hen standing with tail feathers.", "Hen standing near a poster", "Hen on a wooden fence",
                                    "Hen next to a toy tractor", "Hen standing on a stone statue base", "Chicken body part within the group."])
def test_real_chickens_that_merely_have_objects_nearby_are_not_penalised(reason):
    parsed = ov.parse_response(_verdict("chicken", reason, depiction=False), ["detection-1"])
    assert parsed.verdicts["detection-1"].classification == "chicken" and not parsed.issues


def test_the_guard_only_ever_moves_away_from_verified():
    for cls in ("not_chicken", "uncertain"):
        parsed = ov.parse_response(_verdict(cls, "Illustration of a rooster, not a chicken"), ["detection-1"])
        assert parsed.verdicts["detection-1"].classification == cls and not parsed.issues


def test_a_depicted_chicken_never_becomes_a_verified_candidate(local_scores):
    picture = {"candidates": [{"candidate_id": "detection-1", "classification": "chicken", "reason": "Illustration of a rooster",
                               "depiction": True}], "potential_missed_chickens": False, "requires_recovery": False}
    # the detector is very confident (0.9), so the rejection is "contested" and gets a second look: it must agree again
    outcome = ov.validate(IMG, [box(100, 100, 400, 500)], P, Vision(picture, picture))
    assert outcome.accepted == [] and outcome.of(NOT_CHICKEN) and not outcome.of(VERIFIED_CHICKEN)


# ------------------------------------------------------------------------------------ pictures of chickens (scene guard)
def _scene_reply(classes, **extra):
    out = reply(classes)
    out.update(extra)
    return out


def test_a_scene_the_model_calls_a_picture_rechecks_even_locally_accepted_candidates(local_scores):
    local_scores.update({40: 0.97})                       # the on-device classifier accepts the painted hen
    boxes = grid(2)
    vision = Vision(_scene_reply({"detection-2": "chicken"}, scene_is_depiction=True),
                    reply({"detection-1": "not_chicken"}), reply({"detection-2": "not_chicken"}))
    out = ov.validate(IMG, boxes, P, vision)
    assert [d.state for d in out.decisions if d.candidate_id in ("detection-1", "detection-2")] == [NOT_CHICKEN, NOT_CHICKEN]
    assert not out.accepted and "depiction_scene_demoted" in out.issues
    assert "PHYSICALLY PRESENT" in vision.calls[1]


def test_one_box_called_a_drawing_triggers_the_physical_presence_check_for_the_others(local_scores):
    boxes = grid(2)
    boxes[0]["confidence"] = 0.5                          # not a contested (high-confidence) rejection
    flagged = {"candidates": [{"candidate_id": "detection-1", "classification": "not_chicken", "reason": "drawing of a bird"},
                              {"candidate_id": "detection-2", "classification": "chicken", "reason": "group of chicks and a hen"}],
               "potential_missed_chickens": False, "requires_recovery": False}
    vision = Vision(flagged, reply({"detection-2": "not_chicken"}))
    out = ov.validate(IMG, boxes, P, vision)
    assert {d.candidate_id: d.state for d in out.decisions}["detection-2"] == NOT_CHICKEN
    assert not out.accepted


def test_a_box_reason_hint_alone_keeps_the_first_verdict_when_the_second_look_cannot_tell(local_scores):
    """A real chicken next to a printed poster: an undecided second look must not cost the farmer a legitimate scan."""
    boxes = grid(2)
    flagged = {"candidates": [{"candidate_id": "detection-1", "classification": "not_chicken", "reason": "printed poster of a hen"},
                              {"candidate_id": "detection-2", "classification": "chicken", "reason": "live hen pecking"}],
               "potential_missed_chickens": False, "requires_recovery": False}
    out = ov.validate(IMG, boxes, P, Vision(flagged, reply({"detection-2": "uncertain"})))
    assert [b["candidate_id"] for b in out.accepted] == ["detection-2"]


def test_a_depiction_flag_on_a_non_animal_object_does_not_trigger_the_picture_check(local_scores):
    """Measured: a carved pumpkin beside a real hen carried depiction=true and must not demote the hen."""
    boxes = grid(2)
    answer = {"candidates": [{"candidate_id": "detection-1", "classification": "not_chicken", "depiction": True, "reason": "carved pumpkin"},
                             {"candidate_id": "detection-2", "classification": "chicken", "reason": "fluffy grey chicken"}],
              "potential_missed_chickens": False, "requires_recovery": False}
    vision = Vision(answer)
    boxes[0]["confidence"] = 0.5
    out = ov.validate(IMG, boxes, P, vision)
    assert len(vision.calls) == 1 and [b["candidate_id"] for b in out.accepted] == ["detection-2"]


def test_a_real_chicken_next_to_a_poster_survives_the_physical_presence_check(local_scores):
    boxes = grid(2)
    boxes[0]["confidence"] = 0.5                          # the poster box is not a contested (high-confidence) rejection
    vision = Vision(_scene_reply({"detection-1": "not_chicken", "detection-2": "chicken"}, scene_is_depiction=True),
                    reply({"detection-2": "chicken"}))
    out = ov.validate(IMG, boxes, P, vision)
    assert [b["candidate_id"] for b in out.accepted] == ["detection-2"]
    assert out.of(VERIFIED_CHICKEN)[0].evidence["depiction_check"] == "live"


def test_an_ordinary_photo_makes_no_extra_request(local_scores):
    vision = Vision(reply({"detection-1": "chicken", "detection-2": "chicken"}))
    out = ov.validate(IMG, grid(2), P, vision)
    assert len(vision.calls) == 1 and len(out.accepted) == 2


def test_an_unavailable_provider_in_a_picture_scene_never_keeps_a_candidate_verified(local_scores):
    local_scores.update({40: 0.97})
    vision = Vision(_scene_reply({"detection-2": "chicken"}, scene_is_depiction=True), None, None)
    out = ov.validate(IMG, grid(2), P, vision)
    assert not out.accepted
