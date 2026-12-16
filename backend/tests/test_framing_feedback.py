"""Framing feedback: too far / too close / cut off / just right, for camera and upload wording.
Image-space rules only; nothing here claims a physical distance."""
from scan_cv.config import ScanParams
from scan_cv.pipeline import guidance
from scan_cv.validation import validate_detections

P = ScanParams()
W, H = 1000, 800
NO_CAL = {"available": False}
OK_QUALITY = {"issues": [], "ok": True}


def box(x1, y1, x2, y2, c=0.9):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


def one(b):
    return validate_detections([b], W, H, NO_CAL, P)[0]


def guide(boxes, mode="single"):
    return guidance(mode, OK_QUALITY, validate_detections(boxes, W, H, NO_CAL, P), NO_CAL)


def test_large_chicken_fully_inside_is_not_too_close():
    d = one(box(100, 60, 900, 740))              # ~68% of the width, clear margin on every side
    assert d["validation_status"] in ("READY", "INSUFFICIENT_FRAMING")
    d = one(box(150, 100, 850, 700))             # 52% of the frame, not touching a border
    assert d["validation_status"] == "READY"


def test_small_chicken_fully_inside_is_ready_not_too_far():
    assert one(box(380, 300, 620, 520))["validation_status"] == "READY"   # ~6.6% of the frame


def test_far_chicken_says_closer_with_upload_wording():
    d = one(box(450, 350, 560, 440))
    assert d["framing"] == "small" and d["message"] == "Move closer."
    assert d["upload_message"] == "Upload a photo taken closer to the chicken."


def test_chicken_filling_the_frame_is_too_close_even_when_it_touches_borders():
    d = one(box(0, 0, 1000, 800))                # reaches every border AND fills the frame
    assert d["validation_status"] == "INSUFFICIENT_FRAMING" and d["framing"] == "large"
    assert d["message"] == "Move farther away."
    assert d["upload_message"] == "Upload a photo taken farther away."


def test_two_borders_with_a_big_box_is_too_close_not_cut_off():
    assert one(box(0, 0, 700, 560))["framing"] == "large"       # 49%: fills the corner of the frame


def test_small_chicken_cut_by_a_border_is_whole_chicken_message():
    d = one(box(0, 0, 400, 600))                                  # a corner: two borders, the clearest case of a cut-off bird
    assert d["validation_status"] == "PARTIALLY_VISIBLE" and d["framing"] == "cut"
    assert d["message"] == "This chicken is cut off at the edge of the photo. Keep more of it in view."
    assert d["upload_message"] == "This chicken is cut off at the edge of the photo. Upload a photo with more of it in view."
    one_edge = one(box(0, 200, 400, 600))                         # one border only: minor contact now proceeds (adaptive visibility)
    assert one_edge["validation_status"] == "READY" and one_edge["visibility"]["level"] == "SUFFICIENT"


def test_guidance_carries_the_specific_problem_not_a_generic_one():
    far = guide([box(450, 350, 560, 440)])
    close = guide([box(0, 0, 1000, 800)])
    assert (far["framing"], far["message"]) == ("small", "Move closer.")
    assert (close["framing"], close["message"]) == ("large", "Move farther away.")
    assert far["severity"] == close["severity"] == "blocking"


def test_cut_off_bird_is_explained_before_closer_or_farther():
    g = guide([box(450, 350, 560, 440), box(0, 0, 400, 600)], mode="multiple")
    assert g["code"] == "PARTIALLY_VISIBLE" and g["framing"] == "cut"
    assert "INSUFFICIENT_FRAMING" in g["details"]


def test_ready_has_camera_and_upload_wording():
    g = guide([box(300, 200, 700, 600)])
    assert g["code"] == "READY" and g["severity"] == "ok"
    assert g["upload_message"] == "Photo looks good — Ready to scan."


def test_no_chicken_is_never_reported_as_a_framing_problem():
    g = guidance("single", OK_QUALITY, [], NO_CAL)
    assert g["code"] == "NO_CHICKEN" and "framing" not in g


def test_framing_thresholds_are_configurable():
    strict = ScanParams(too_close_area_fraction=0.30)
    d = validate_detections([box(150, 100, 850, 700)], W, H, NO_CAL, strict)[0]
    assert d["framing"] == "large"
