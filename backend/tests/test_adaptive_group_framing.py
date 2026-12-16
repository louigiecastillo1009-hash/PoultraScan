"""Group-aware framing: a bird in a group photo is judged by its own original-resolution size, not by its share of the frame.
Single-bird behaviour, occlusion/cut-off/blur safeguards and object verification are unchanged."""
import dataclasses
import os

import pytest

from scan_cv.config import ScanParams, load_params
from scan_cv.validation import (INSUFFICIENT_FRAMING, OBSTRUCTED, PARTIALLY_VISIBLE, READY, flock_region,
                                validate_detections)

P = ScanParams()
NOCAL = {"available": False}


def box(x, y, w, h, conf=0.8):
    return {"x1": x, "y1": y, "x2": x + w, "y2": y + h, "confidence": conf}


def grid(n, side, W, H):
    """n non-overlapping boxes of `side` px, well inside the frame."""
    return [box(80 + (i % 3) * (side + 60), 80 + (i // 3) * (side + 60), side, side) for i in range(n)]


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
@pytest.mark.parametrize("W,H", [(1536, 2048), (2048, 1536), (4000, 3000)])
def test_one_to_six_birds_of_enough_pixels_proceed_in_a_group_photo_portrait_or_landscape(n, W, H):
    ds = validate_detections(grid(n, 220, W, H), W, H, NOCAL, P, group=True)
    assert [d["validation_status"] for d in ds] == [READY] * n                     # 220 px, about 1-2% of a big frame each
    assert all(d["framing_advisory"] == "MOVE_CLOSER" for d in ds if d["area_fraction"] < P.min_box_area_fraction)


def test_the_same_small_share_is_still_rejected_for_a_single_bird_scan():
    d = validate_detections([box(300, 300, 220, 220)], 1536, 2048, NOCAL, P, group=False)[0]
    assert d["validation_status"] == INSUFFICIENT_FRAMING and d["framing"] == "small"
    assert d["upload_message"] == "Upload a photo taken closer to the chicken."


def test_a_genuinely_tiny_or_distant_bird_in_a_group_is_still_too_far():
    ds = validate_detections([box(100, 100, 200, 200), box(600, 600, 110, 110)], 4000, 3000, NOCAL, P, group=True)
    assert ds[0]["validation_status"] == READY
    assert ds[1]["validation_status"] == INSUFFICIENT_FRAMING and ds[1]["framing"] == "small"     # 110 px < 160 px
    assert "closer" in ds[1]["upload_message"]


def test_below_the_count_only_floor_a_bird_is_counted_but_never_assessed():
    d = validate_detections([box(100, 100, 50, 50)], 1536, 2048, NOCAL, P, group=True)[0]
    assert d["validation_status"] == "COUNT_ONLY" and d["valid"] is False


def test_overlap_cut_off_and_low_confidence_safeguards_are_unchanged_in_groups():
    ds = validate_detections([box(200, 200, 300, 300), box(220, 220, 300, 300)], 1536, 2048, NOCAL, P, group=True)
    assert all(d["validation_status"] == OBSTRUCTED for d in ds)                                  # heavy overlap
    edge = validate_detections([box(0, 0, 300, 300)], 1536, 2048, NOCAL, P, group=True)[0]      # a corner: two borders
    assert edge["validation_status"] == PARTIALLY_VISIBLE
    weak = validate_detections([box(500, 500, 300, 300, conf=0.2)], 1536, 2048, NOCAL, P, group=True)[0]
    assert weak["validation_status"] == "LOW_CONFIDENCE"


def test_a_bird_filling_the_frame_is_still_too_close_in_groups():
    d = validate_detections([box(100, 100, 1300, 1700)], 1536, 2048, NOCAL, P, group=True)[0]
    assert d["validation_status"] == INSUFFICIENT_FRAMING and d["framing"] == "large"


def test_the_old_rule_can_be_restored_with_one_setting(monkeypatch):
    monkeypatch.setenv("SCAN_GROUP_MIN_SIDE_PX", "1e9")
    p = load_params()
    assert p.group_min_side_px == 1e9
    d = validate_detections([box(300, 300, 220, 220)], 1536, 2048, NOCAL, p, group=True)[0]
    assert d["validation_status"] == INSUFFICIENT_FRAMING


def test_one_unsuitable_bird_does_not_invalidate_the_others():
    ds = validate_detections(grid(5, 220, 1536, 2048) + [box(1200, 1500, 90, 90)], 1536, 2048, NOCAL, P, group=True)
    assert [d["validation_status"] for d in ds].count(READY) == 5 and ds[5]["validation_status"] != READY


# ---- flock region ---------------------------------------------------------------------------------------------
def test_flock_region_covers_every_chicken_stays_in_the_image_and_is_context_only():
    ds = validate_detections(grid(4, 220, 1536, 2048), 1536, 2048, NOCAL, P, group=True)
    r = flock_region(ds, 1536, 2048)
    assert r["coordinate_space"] == "original_image_px" and r["context_only"] is True and r["chickens"] == 4
    for d in ds:
        b = d["bounding_box"]
        assert r["x"] <= b["x"] and r["y"] <= b["y"] and b["x"] + b["width"] <= r["x"] + r["width"] + 0.2
    assert r["x"] >= 0 and r["y"] >= 0 and r["x"] + r["width"] <= 1536.1 and r["y"] + r["height"] <= 2048.1
    assert flock_region(ds, 1536, 2048) == r                                                       # computed once, deterministic


def test_flock_region_ignores_count_only_boxes_and_empty_scenes():
    assert flock_region([], 100, 100) is None
    ds = validate_detections([box(100, 100, 40, 40)], 1536, 2048, NOCAL, P, group=True)
    assert flock_region(ds, 1536, 2048) is None


# ---- the developer's photograph (skipped when it is not on this machine) -----------------------------------------
PHOTO = os.path.join(os.path.expanduser("~"), "Downloads", "957152035_1595976138924802_3543918301246364442_n.jpg")


@pytest.mark.skipif(not os.path.exists(PHOTO), reason="developer photograph not available")
def test_the_six_chicken_photograph_no_longer_fails_on_the_frame_share_rule(monkeypatch):
    from scan_cv import pipeline
    data = open(PHOTO, "rb").read()
    new = pipeline.analyze(data, "multiple")
    monkeypatch.setenv("SCAN_GROUP_MIN_SIDE_PX", "1e9")
    old = pipeline.analyze(data, "multiple", params=load_params())
    far_old = [d for d in old["detections"] if d["validation_status"] == INSUFFICIENT_FRAMING and d["framing"] == "small"]
    far_new = [d for d in new["detections"] if d["validation_status"] == INSUFFICIENT_FRAMING and d["framing"] == "small"]
    assert len(far_old) >= 1 and far_new == []                                   # the rule that produced the message
    assert new["image_width"] == 1536 and new["image_height"] == 2048
    assert all(d["short_side_px"] >= 160 for d in new["detections"] if d["valid"])  # judged on original-resolution pixels
