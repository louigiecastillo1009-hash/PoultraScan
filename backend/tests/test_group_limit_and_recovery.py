"""Group limit (1-6 chickens), missed-detection recovery and count audit. Detector output is faked, so these tests
prove the application LOGIC (limits, deduplication, bounded recovery, honesty about uncertainty). They say nothing
about real detection accuracy, which needs independently annotated photographs (see CHICKEN_COUNT_VALIDATION.md)."""
import cv2
import numpy as np
import pytest

from scan_cv import pipeline, recovery
from scan_cv.config import ScanParams
from utils.user_messages import SCAN_MESSAGES

P = ScanParams()
W, H = 1000, 800
IMG = np.random.default_rng(1).integers(90, 190, (H, W, 3), dtype=np.uint8)
DATA = cv2.imencode(".jpg", IMG, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()


def box(x1, y1, x2, y2, c=0.9):
    return {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2), "confidence": c}


def grid(n, conf=0.9):
    """n well-separated, fully visible, valid-sized chickens (4 columns x 2 rows)."""
    out = []
    for i in range(n):
        col, row = i % 4, i // 4
        x, y = 40 + col * 240, 60 + row * 360
        out.append(box(x, y, x + 200, y + 300, conf))
    return out


@pytest.fixture
def fake_detector(monkeypatch):
    def install(boxes):
        monkeypatch.setattr(pipeline, "detect", lambda image, params: [dict(b) for b in boxes])
        monkeypatch.setattr(pipeline, "enhance", lambda im, bx, p, e: (bx, {"mode": "standard", "tiles": 0, "reason": None}))
    return install


# ---------------------------------------------------------------- one-to-six rule, applied AFTER detection
@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_one_to_six_chickens_are_all_analysed_and_accepted(fake_detector, n):
    fake_detector(grid(n))
    result = pipeline.analyze(DATA, "multiple")
    assert result["total_detected"] == n and len(result["detections"]) == n
    assert result["accepted"] is True and result["group_limit"]["exceeded"] is False
    assert len({d["detection_id"] for d in result["detections"]}) == n          # each chicken has its own identity


def test_zero_chickens_asks_for_another_scan(fake_detector):
    fake_detector([])
    result = pipeline.analyze(DATA, "multiple")
    assert result["total_detected"] == 0 and result["accepted"] is False
    assert result["guidance"]["code"] == "NO_CHICKEN"


@pytest.mark.parametrize("n", [7, 8])
def test_a_live_frame_with_a_few_extra_candidates_is_not_blocked_before_verification(fake_detector, n):
    """Six chickens and a bucket look like 7 raw boxes. The live frame must still allow a verification capture; the
    backend's VERIFIED count (not this raw count) decides whether the group is too large."""
    fake_detector(grid(n))
    result = pipeline.analyze(DATA, "multiple")
    assert result["total_detected"] == n and len(result["detections"]) == n          # never truncated
    assert result["guidance"]["code"] != "TOO_MANY_CHICKENS" and result["guidance"]["can_capture"] is True
    assert result["guidance"]["notice_code"] == "NEEDS_VERIFICATION"
    assert result["guidance"]["notice"] == "Some detections need verification."


def test_a_live_frame_too_crowded_to_verify_is_still_refused(fake_detector):
    fake_detector([box(10 + i * 75, 100, 75 + i * 75, 340) for i in range(13)])
    result = pipeline.analyze(DATA, "multiple")
    assert result["accepted"] is False and result["guidance"]["code"] == "TOO_MANY_CHICKENS"


@pytest.mark.parametrize("n", [7, 8])
def test_more_than_six_is_refused_but_every_detection_is_still_reported(fake_detector, n):
    fake_detector(grid(n))
    # A final photo (a verifier is given): the group rule applies and every detection is still reported.
    result = pipeline.analyze(DATA, "multiple", verifier=lambda b: {"present": True, "count": n, "other": "", "clear_enough": True})
    # The detector is NOT truncated to six: the farmer is told to scan a smaller group, and all boxes are returned.
    assert result["total_detected"] == n and len(result["detections"]) == n
    assert result["accepted"] is False and result["group_limit"] == {"max": 6, "detected": n, "exceeded": True}
    assert result["guidance"]["code"] == "TOO_MANY_CHICKENS"
    assert result["guidance"]["message"] == "Scan up to 6 chickens at a time."
    assert result["guidance"]["can_capture"] is False


def test_group_limit_is_configurable_not_hardcoded(fake_detector):
    fake_detector(grid(4))
    result = pipeline.analyze(DATA, "multiple", params=ScanParams(max_group_size=3),
                              verifier=lambda b: {"present": True, "count": 4, "other": "", "clear_enough": True})
    assert result["accepted"] is False and result["guidance"]["message"] == "Scan up to 3 chickens at a time."


def test_single_mode_is_unchanged_and_still_strict(fake_detector):
    fake_detector(grid(2))
    result = pipeline.analyze(DATA, "single")
    assert result["accepted"] is False and result["guidance"]["code"] == "MULTIPLE_DETECTED"


def test_over_limit_message_text_is_the_required_wording():
    assert SCAN_MESSAGES["TOO_MANY"].format(max=6) == "Scan up to 6 chickens at a time."
    assert SCAN_MESSAGES["POSSIBLE_MISSED"] == "Some chickens may have been missed. Try another scan."


# ---------------------------------------------------------------- recovery signals
def test_a_clean_standard_result_triggers_no_recovery():
    assert recovery.signals(grid(3), [], W, H, P) == []


def test_each_suspicion_has_its_own_signal():
    assert "no_detections" in recovery.signals([], [], W, H, P)
    assert "weak_candidates" in recovery.signals(grid(2), [box(800, 600, 900, 780, 0.35)], W, H, P)
    assert "small_boxes" in recovery.signals([box(10, 10, 60, 70), box(100, 10, 150, 70)], [], W, H, P)
    assert "crowded" in recovery.signals([box(100, 100, 400, 400), box(250, 100, 550, 400)], [], W, H, P)
    assert "at_group_limit" in recovery.signals(grid(6), [], W, H, P)
    assert "at_group_limit" not in recovery.signals(grid(5), [], W, H, P)


def test_a_weak_box_inside_an_accepted_chicken_is_not_a_missed_chicken():
    inside = box(60, 100, 120, 200, 0.4)
    assert recovery.uncovered_weak(grid(1), [inside], P) == []


# ---------------------------------------------------------------- bounded recovery
def tiles_returning(found, info=None):
    calls = []

    def tiled(image, params):
        calls.append(params.min_confidence)
        return [dict(b) for b in found], info or {"tiles": 4, "timed_out": False, "refused": False}
    tiled.calls = calls
    return tiled


def test_recovery_does_not_run_when_nothing_is_suspicious():
    tiled = tiles_returning([])
    boxes, info = recovery.recover(IMG, grid(3), [], P, tiled_detector=tiled)
    assert boxes == grid(3) and info["triggered"] is False and tiled.calls == []


def test_recovery_adds_a_confident_missed_chicken_found_by_a_tile():
    missed = box(40, 420, 240, 720, 0.8)
    standard = [grid(1)[0]]
    boxes, info = recovery.recover(IMG, standard, [box(900, 700, 960, 780, 0.3)], P, tiled_detector=tiles_returning([missed]),
                                   merge=lambda bs, p: bs)
    assert missed in boxes and info["added"] == 1 and info["triggered"] and info["tiles"] == 4


def test_recovery_runs_the_tiles_at_the_weak_floor_once():
    tiled = tiles_returning([])
    recovery.recover(IMG, grid(1), [box(900, 700, 960, 780, 0.3)], P, tiled_detector=tiled)
    assert tiled.calls == [P.weak_floor]                         # one bounded extra pass, not one per signal


def test_a_weak_box_is_promoted_only_when_an_independent_pass_agrees():
    weak = box(700, 450, 900, 750, 0.35)
    agreeing_tile = box(705, 455, 905, 755, 0.33)                # below min_confidence but at the same place
    boxes, info = recovery.recover(IMG, grid(1), [weak], P, tiled_detector=tiles_returning([agreeing_tile]),
                                   merge=lambda bs, p: bs)
    assert agreeing_tile in boxes and info["promoted"] == 1

    boxes, info = recovery.recover(IMG, grid(1), [weak], P, tiled_detector=tiles_returning([]), merge=lambda bs, p: bs)
    assert weak not in boxes and len(boxes) == 1 and info["promoted"] == 0     # never promoted on one look
    assert "weak_candidates" in info["unresolved"]                              # and the doubt is reported, not hidden


def test_a_lone_weak_tile_box_without_a_standard_weak_box_is_not_added():
    stray = box(700, 450, 900, 750, 0.33)
    boxes, info = recovery.recover(IMG, grid(5), [], P, tiled_detector=tiles_returning([stray]), merge=lambda bs, p: bs)
    assert stray not in boxes and len(boxes) == 5


def test_small_photos_are_not_tiled():
    small = np.zeros((300, 400, 3), np.uint8)
    tiled = tiles_returning([])
    boxes, info = recovery.recover(small, [], [], P, tiled_detector=tiled)
    assert tiled.calls == [] and info["skipped"] == "image_too_small_to_tile" and info["triggered"] is False


def test_tile_overlap_duplicates_are_removed_by_the_real_merge():
    from scan_cv import detector
    standard = grid(2)
    duplicate_from_tile = dict(standard[0], confidence=0.85)     # the same bird seen again by an overlapping tile
    boxes, info = recovery.recover(IMG, standard, [box(900, 700, 960, 780, 0.3)], P,
                                   tiled_detector=tiles_returning([duplicate_from_tile]), merge=detector.merge_boxes)
    assert len(boxes) == 2


def test_neighbouring_chickens_are_not_merged_just_because_they_are_close():
    from scan_cv import detector
    a, b = box(100, 100, 400, 500, 0.9), box(380, 110, 680, 500, 0.88)       # 20 px overlap, two birds
    assert len(detector.merge_boxes([a, b], P)) == 2


# ---------------------------------------------------------------- AI count is a verification signal, never a detection
def test_ai_count_is_not_asked_when_recovery_left_no_doubt():
    called = []
    assert pipeline.verify_group_count(lambda b: called.append(1), DATA, 3, [], P) is None and not called


def test_ai_count_is_recorded_and_disagreement_is_visible():
    check = pipeline.verify_group_count(lambda b: {"count": 5, "sources": ["a", "b"]}, DATA, 3, ["weak_candidates"], P)
    assert check["ai"] == 5 and check["local"] == 3 and check["agree"] is False


def test_a_failing_or_silent_ai_check_leaves_the_local_count_alone():
    def boom(_):
        raise RuntimeError("provider down")
    assert pipeline.verify_group_count(boom, DATA, 3, ["weak_candidates"], P) is None
    assert pipeline.verify_group_count(lambda b: {"count": None}, DATA, 3, ["weak_candidates"], P)["ai"] is None


def _recognised(monkeypatch):
    monkeypatch.setattr(pipeline.gate, "chicken_score", lambda *_: 0.9)
    monkeypatch.setattr(pipeline.gate, "best_crop_score", lambda *_: 0.9)


def test_ai_saying_more_than_six_asks_for_a_smaller_group_without_inventing_boxes(fake_detector, monkeypatch):
    _recognised(monkeypatch)
    fake_detector(grid(6))
    result = pipeline.analyze(DATA, "multiple", verifier=lambda b: {"present": True, "count": 6},
                              count_checker=lambda b: {"count": 8, "sources": ["x", "y"]})
    assert result["total_detected"] == 6 and len(result["detections"]) == 6        # still only what has a region
    assert result["accepted"] is False and result["guidance"]["code"] == "TOO_MANY_CHICKENS"
    assert result["count_audit"]["ai_check"]["ai"] == 8


def test_ai_saying_slightly_more_adds_a_notice_but_still_scans_the_detected_chickens(fake_detector, monkeypatch):
    _recognised(monkeypatch)
    fake_detector(grid(5) + [])
    # a sixth, weak candidate keeps the doubt alive (no corroboration is possible in this fake)
    monkeypatch.setattr(pipeline, "detect", lambda image, params: grid(5) + [box(900, 700, 960, 780, 0.35)] if params.min_confidence < 0.5 else grid(5))
    monkeypatch.setattr(pipeline.recovery, "recover", lambda image, boxes, weak, params: (boxes, {
        "triggered": True, "reasons": ["weak_candidates"], "original_count": 5, "tiles": 4, "added": 0, "promoted": 0,
        "timed_out": False, "refused": False, "skipped": None, "unresolved": ["weak_candidates"]}))
    result = pipeline.analyze(DATA, "multiple", verifier=lambda b: {"present": True, "count": 5},
                              count_checker=lambda b: {"count": 6, "sources": ["x", "y"]})
    assert result["accepted"] is True and len(result["detections"]) == 5
    assert result["guidance"]["notice"] == "Some chickens may have been missed. Try another scan."


def test_count_audit_keeps_original_recovered_and_verified_counts(fake_detector):
    fake_detector(grid(3))
    audit = pipeline.analyze(DATA, "multiple")["count_audit"]
    assert audit["original_detected"] == 3 and audit["recovered_detected"] == 3 and audit["verified_detected"] == 3
    assert audit["user_confirmed"] is None and audit["analyzed"] is None
