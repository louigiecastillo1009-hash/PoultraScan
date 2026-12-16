"""Adaptive visibility: edge contact is evidence, not an automatic rejection.

Software correctness only (boxes, statuses, routing). Nothing here measures how accurate a weight is for a clipped bird, and the
numbers in ScanParams (160 px, aspect 2.5, peer ratio 0.4) are engineering choices, not validated body-visibility percentages.
Semantic object verification is a separate, earlier stage and is exercised in test_object_validation.py.
"""
import io

import cv2
import numpy as np
import pytest
from PIL import Image

from scan_cv.config import ScanParams, load_params
from scan_cv.quality import measure_quality
from scan_cv.validation import (INSUFFICIENT, OBSTRUCTED, PARTIALLY_VISIBLE, READY, SUFFICIENT, FULL,
                                validate_detections)

P = ScanParams()
NOCAL = {"available": False}
W, H = 1536, 2048


def box(x, y, w, h, conf=0.8):
    return {"x1": x, "y1": y, "x2": x + w, "y2": y + h, "confidence": conf}


def run(boxes, group=True, params=P, w=W, h=H):
    return validate_detections(boxes, w, h, NOCAL, params, group=group)


# ---- levels ---------------------------------------------------------------------------------------------------------
def test_a_fully_visible_chicken_is_level_full_and_geometry_eligible():
    d = run([box(500, 800, 300, 300)])[0]
    assert d["validation_status"] == READY and d["visibility"]["level"] == FULL
    assert d["visibility"]["geometry_eligible"] is True and d["visibility_advisory"] is None


@pytest.mark.parametrize("name,b", [
    ("left", box(0, 800, 300, 300)),
    ("right", box(W - 300, 800, 300, 300)),
    ("top", box(600, 0, 300, 300)),
    ("bottom", box(600, H - 300, 300, 300)),
    ("left, a few pixels inside the border", box(8, 800, 300, 300)),     # inside the 1% margin: contact, not clipping evidence
])
def test_a_bird_touching_one_edge_proceeds_to_approximate_assessment(name, b):
    d = run([b])[0]
    assert d["validation_status"] == READY and d["valid"] is True, name
    assert d["visibility"]["level"] == SUFFICIENT and d["visibility_advisory"] == "EDGE_CONTACT"
    assert d["visibility"]["geometry_eligible"] is False        # geometry and visual estimation are separate eligibilities
    assert len(d["visibility"]["edges"]) == 1


def test_a_bird_just_outside_the_edge_margin_is_not_edge_contact():
    d = run([box(40, 800, 300, 300)])[0]                        # 40 px > 1% of 1536
    assert d["visibility"]["level"] == FULL and d["visibility"]["edges"] == []


def test_minor_tail_or_wing_clipping_looks_like_one_edge_contact_and_proceeds():
    peers = [box(400, 700, 320, 300), box(800, 1200, 330, 310)]
    clipped = box(W - 280, 900, 280, 290)                       # a bird whose rear is at the right border
    ds = run(peers + [clipped])
    assert [d["validation_status"] for d in ds] == [READY, READY, READY]
    assert ds[2]["visibility"]["peer_area_ratio"] is not None and ds[2]["visibility"]["peer_area_ratio"] >= P.edge_min_peer_area_ratio


def test_moderate_overlap_still_proceeds_but_severe_occlusion_does_not():
    ok = run([box(300, 800, 300, 300), box(520, 800, 300, 300)])            # about 27% shared: below the existing 35% limit
    assert [d["validation_status"] for d in ok] == [READY, READY]
    bad = run([box(300, 800, 300, 300), box(380, 820, 300, 300)])
    assert all(d["validation_status"] == OBSTRUCTED for d in bad)


# ---- genuinely insufficient evidence stays restricted ----------------------------------------------------------------------
def test_most_of_the_chicken_outside_the_frame_is_insufficient():
    d = run([box(-380, 800, 500, 300)])[0]                      # the detector's own box extends far outside the photo
    assert d["validation_status"] == PARTIALLY_VISIBLE and d["visibility"]["reason"] == "BOX_EXCEEDS_FRAME"
    assert d["upload_message"] == "This chicken is cut off at the edge of the photo. Upload a photo with more of it in view."


def test_a_head_only_strip_along_the_border_is_insufficient():
    sliver = run([box(0, 700, 110, 400)])[0]                    # short side 110 px
    assert sliver["validation_status"] == PARTIALLY_VISIBLE and sliver["visibility"]["reason"] == "EDGE_SMALL"
    long_strip = run([box(0, 400, 200, 700)])[0]               # 200 px wide but 3.5x as tall: a strip, not a body
    assert long_strip["visibility"]["reason"] == "EDGE_SLIVER" and long_strip["validation_status"] == PARTIALLY_VISIBLE


def test_a_bird_in_a_corner_touches_two_borders_and_is_insufficient():
    d = run([box(0, 0, 320, 320)])[0]
    assert d["validation_status"] == PARTIALLY_VISIBLE and d["visibility"]["reason"] == "EDGE_CORNER"


def test_an_edge_bird_far_smaller_than_its_unclipped_neighbours_is_insufficient():
    ds = run([box(400, 700, 420, 420), box(900, 1200, 400, 400), box(W - 200, 900, 200, 200)])
    assert ds[2]["visibility"]["reason"] == "EDGE_SMALLER_THAN_PEERS" and ds[2]["validation_status"] == PARTIALLY_VISIBLE
    assert ds[0]["valid"] and ds[1]["valid"]                   # one unsuitable bird never invalidates the others


def test_a_genuinely_tiny_bird_is_count_only_whatever_its_position():
    assert run([box(700, 900, 50, 50)])[0]["validation_status"] == "COUNT_ONLY"
    assert run([box(0, 900, 50, 50)])[0]["validation_status"] == "COUNT_ONLY"


def test_a_confident_threshold_is_unchanged_a_weak_edge_box_is_still_low_confidence():
    d = run([box(0, 800, 300, 300, conf=0.2)])[0]
    assert d["validation_status"] == "LOW_CONFIDENCE"


def test_an_extremely_blurry_photo_is_still_refused_by_the_quality_gate():
    rng = np.random.default_rng(1)
    sharp = rng.integers(0, 255, (480, 640, 3), dtype=np.uint8)
    blurred = cv2.GaussianBlur(sharp, (0, 0), 25)
    assert "BLURRY" not in measure_quality(sharp, P)["issues"]
    assert "BLURRY" in measure_quality(blurred, P)["issues"]


# ---- rollback / single mode / coordinates ---------------------------------------------------------------------------------
def test_one_setting_restores_the_previous_any_edge_contact_rule(monkeypatch):
    monkeypatch.setenv("SCAN_EDGE_VISIBILITY_ENABLED", "false")
    p = load_params()
    assert p.edge_visibility_enabled is False
    d = run([box(W - 300, 800, 300, 300)], params=p)[0]
    assert d["validation_status"] == PARTIALLY_VISIBLE and d["visibility"]["reason"] == "EDGE_CONTACT"
    assert d["message"] == "Keep the whole chicken visible."    # the old wording, not the new specific one


def test_single_bird_mode_follows_the_same_visibility_policy():
    d = run([box(W - 400, 700, 400, 700)], group=False)[0]
    assert d["visibility"]["level"] == SUFFICIENT and d["validation_status"] == READY


def test_boxes_are_clipped_to_the_image_and_reported_in_original_pixels():
    d = run([box(W - 300, 800, 330, 300)])[0]                   # detector box 30 px beyond the border
    b = d["bounding_box"]
    assert b["x"] + b["width"] <= W + 0.1 and d["short_side_px"] == 300.0
    assert d["visibility"]["level"] == SUFFICIENT                # 91% of the box is inside: above the 80% rule


# ---- original-resolution crop extraction for an edge bird ------------------------------------------------------------
def test_the_crop_of_an_edge_touching_bird_is_cut_from_the_original_pixels_without_leaving_the_image():
    from utils.image_cropper import crop_chicken_image
    img = np.zeros((1500, 2000, 3), np.uint8)
    img[600:900, 1700:2000] = (240, 240, 240)                   # a bright bird at the right border, 300 x 300 px
    ok, enc = cv2.imencode(".jpg", img)
    out = crop_chicken_image(enc.tobytes(), 1850, 750, 300, 300)      # the cropper takes the box CENTRE (center_xywh_pixels)
    crop = Image.open(io.BytesIO(out))
    assert crop.size == (330, 360)                                 # 10% context on three sides; clamped at the right border
    arr = np.asarray(crop.convert("L"))
    assert arr.mean() > 150                                         # the bright bird is ~76% of the crop; nothing was invented
