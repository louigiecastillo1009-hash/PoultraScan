import math

from scan_cv.geometry import ellipsoid_volume_cm3, fuse_views, view_features

CAL = {"available": True, "px_per_cm": 10.0, "method": "aruco_marker_plane"}


def seg(length, width, area=5000, edge=None):
    return {"reliable": True, "oriented_length_px": length, "oriented_width_px": width, "mask_area_px": area,
            "length_to_width": round(length / width, 3), "touches_edge": edge or []}


def test_unreliable_mask_gives_no_features_and_none_not_zero():
    f = view_features({"reliable": False, "reason": "LOW_MASK_QUALITY"}, CAL)
    assert not f["available"] and f["length_px"] is None and f["length_cm"] is None and f["reason"] == "LOW_MASK_QUALITY"


def test_centimetres_only_with_calibration():
    assert view_features(seg(300, 200), CAL)["length_cm"] == 30.0
    uncal = view_features(seg(300, 200), {"available": False})
    assert uncal["length_px"] == 300 and uncal["length_cm"] is None and uncal["area_cm2"] is None


def test_truncated_mask_is_flagged():
    assert view_features(seg(300, 200, edge=["left"]), CAL)["reason"] == "MASK_TOUCHES_FRAME_EDGE"


def test_ellipsoid_formula_and_invalid_inputs():
    assert math.isclose(ellipsoid_volume_cm3(20, 10, 12), math.pi * 20 * 10 * 12 / 6)
    assert ellipsoid_volume_cm3(20, None, 12) is None and ellipsoid_volume_cm3(20, 0, 12) is None


def test_fusion_needs_session_calibration_and_consistent_lengths():
    side, top = view_features(seg(300, 120), CAL), view_features(seg(310, 100), CAL)
    ok = fuse_views(side, top, same_session=True)
    assert ok["status"] == "OK" and ok["length_cm"] == 30.5 and ok["height_cm"] == 12.0 and ok["width_cm"] == 10.0
    assert ok["ellipsoid_volume_cm3"] and "not_a_mass_and_no_density_applied" in ok["limitations"] and "weight_kg" not in ok
    assert fuse_views(side, top, same_session=False)["status"] == "SESSION_NOT_CONFIRMED"
    assert fuse_views(side, None, same_session=True)["status"] == "INCOMPLETE"
    uncal = view_features(seg(300, 120), {"available": False})
    assert fuse_views(uncal, top, same_session=True)["status"] == "CALIBRATION_REQUIRED"
    far = view_features(seg(500, 100), CAL)
    assert fuse_views(side, far, same_session=True)["status"] == "VIEWS_INCONSISTENT"
