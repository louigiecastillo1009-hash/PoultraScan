"""ROI, scale-aware features, camera angle, quality tiers, provenance-aware weight selection and the benchmark helpers."""
import ast
import os
import types

import cv2
import numpy as np
import pytest

from scan_cv import distance_features as dfeat
from scan_cv import roi, view_angle
from scripts import benchmark_distance_consistency as bench
from services import fat_oil_engine
from services import scan_quality_tier as tiers
from services.weight_selection import select_weight, select_with_provenance

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _scene(h=400, w=600, box=(150, 100, 300, 160)):
    img = np.random.default_rng(0).integers(0, 255, (h, w, 3), dtype=np.uint8)
    mask = np.zeros((h, w), bool)
    x, y, bw, bh = box
    cv2.ellipse(mask.view(np.uint8), (x + bw // 2, y + bh // 2), (bw // 2, bh // 2), 0, 0, 360, 1, -1)
    return img, mask.astype(bool), {"x": x, "y": y, "width": bw, "height": bh}


# ---------------------------------------------------------------- ROI
def test_roi_keeps_aspect_ratio_and_maps_back_exactly():
    img, mask, box = _scene()
    r = roi.extract_roi(img, box, mask, out_size=256)
    g = r["geometry"]
    assert r["roi"].shape == (256, 256, 3)
    crop_w = g["crop_box_original"][2] - g["crop_box_original"][0]
    crop_h = g["crop_box_original"][3] - g["crop_box_original"][1]
    ys, xs = np.nonzero(r["roi_mask"])                     # content keeps the crop's aspect ratio (uniform scale)
    assert abs(((xs.max() - xs.min()) / (ys.max() - ys.min())) - 300 / 160) < 0.08
    assert g["resize_factor"] == pytest.approx(256 / max(crop_w, crop_h))
    pt = np.array([[100.0, 50.0], [200.0, 120.0]])
    back = roi.roi_to_original(roi.original_to_roi(pt, g), g)
    assert np.allclose(back, pt, atol=1e-6)               # coordinates round-trip to the ORIGINAL photo


def test_roi_mask_aligned_with_pixels_and_original_geometry_recorded():
    img, mask, box = _scene()
    r = roi.extract_roi(img, box, mask, out_size=300)
    g = r["geometry"]
    assert g["original_size"] == [600, 400] and g["mask_area_px_original"] == int(mask.sum())
    inside = r["roi"][r["roi_mask"]]
    outside = r["roi"][~r["roi_mask"]]
    assert inside.size and (outside == roi.NEUTRAL_GREY).all(axis=1).mean() > 0.95   # rest is neutral (edge pixels blend)
    ys, xs = np.nonzero(r["roi_mask"])
    pts = roi.roi_to_original(np.stack([xs, ys], 1)[::97], g)
    assert mask[np.clip(pts[:, 1].round().astype(int), 0, 399), np.clip(pts[:, 0].round().astype(int), 0, 599)].mean() > 0.9


def test_roi_without_mask_is_plain_crop_and_says_so():
    img, _, box = _scene()
    r = roi.extract_roi(img, box, None)
    assert r["background_removed"] is False and r["has_mask"] is False


@pytest.mark.parametrize("box", [{"x": 10, "y": 10, "width": 0, "height": 50}, {"x1": 5, "y1": 5, "x2": 3, "y2": 9},
                                 {"x": 599, "y": 399, "width": 2, "height": 2}, {"foo": 1}])
def test_invalid_crops_raise_instead_of_returning_the_whole_photo(box):
    img, _, _ = _scene()
    with pytest.raises(roi.InvalidROI):
        roi.extract_roi(img, box, None)


def test_roi_rejects_misaligned_mask_and_anchor_is_explicit():
    img, mask, box = _scene()
    with pytest.raises(roi.InvalidROI):
        roi.extract_roi(img, box, mask[:-1])
    top = roi.extract_roi(img, box, None, anchor="topleft")["geometry"]["bbox_original"]
    cen = roi.extract_roi(img, box, None, anchor="center")["geometry"]["bbox_original"]
    assert top[0] == 150 and cen[0] == 0.0 or cen[0] == 0                  # centre anchor shifts by half the width


def test_branches_are_separate_and_original_is_untouched():
    img, mask, box = _scene()
    before = img.copy()
    b = roi.branches(img, {"bounding_box": box}, mask, {"available": False})
    assert b["A_original"]["image"] is img and np.array_equal(img, before)
    assert b["B_roi"]["image"].shape[0] == 384 and "calibration" not in b["B_roi"]
    assert b["C_geometry"]["original_size"] == [600, 400]


def test_independent_inputs_reject_ground_truth_like_keys():
    roi.assert_independent({"crop": 1, "geometry": 2})
    for bad in ("actual_kg", "weight_label", "filename", "scale_reading"):
        with pytest.raises(AssertionError):
            roi.assert_independent({bad: 1})
    assert "label" not in " ".join(roi.extract_roi.__code__.co_varnames)   # the service takes no label argument


# ---------------------------------------------------------------- features
def test_pixel_vs_normalised_under_uniform_scaling():
    _, m1, _ = _scene()
    big = cv2.resize(m1.astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST).astype(bool)
    p1, n1 = dfeat.pixel_and_normalised(m1)
    p2, n2 = dfeat.pixel_and_normalised(big)
    assert p2["mask_area_px"] == pytest.approx(4 * p1["mask_area_px"], rel=0.05)      # pixel features scale
    assert p2["occupancy"] == pytest.approx(p1["occupancy"] * 4 / 4, rel=0.05)          # (image area also x4: unchanged)
    for k in ("aspect", "solidity", "bbox_fill", "axis_ratio"):
        assert n2[k] == pytest.approx(n1[k], rel=0.05)                                   # these do not
    assert dfeat.PROVENANCE["compactness"]["resolution_sensitive"] is True               # perimeter-based: pixelation matters


def test_calibrated_features_only_with_valid_calibration():
    _, mask, _ = _scene()
    none = dfeat.extract(mask, None)
    assert none["calibrated"] is None and none["status"] == "OK"
    assert dfeat.extract(mask, {"available": False, "reason": "NO_MARKER"})["calibrated"] is None
    ok = dfeat.extract(mask, {"available": True, "valid": True, "px_per_cm": 10.0})["calibrated"]
    assert ok["body_length_cm"] == pytest.approx(dfeat.extract(mask)["pixel"]["major_axis_px"] / 10.0)
    assert dfeat.extract(mask, {"available": True, "valid": True, "px_per_cm": 0})["calibrated"] is None


def test_relative_depth_is_never_metric():
    block = dfeat.depth_block({"available": True, "depth_median": 0.5, "depth_std": 0.1})
    assert block["metric"] is False and "not metres" in block["note"]
    assert dfeat.depth_block({"available": False}) is None
    assert all(dfeat.PROVENANCE[k]["metric"] is False for k in dfeat.DEPTH)
    assert all(dfeat.PROVENANCE[k]["unit"] == "cm" or "cm" in dfeat.PROVENANCE[k]["unit"] for k in dfeat.CALIBRATED)


def test_unusable_mask_gives_no_features():
    assert dfeat.extract(np.zeros((50, 50), bool))["status"] == "NO_USABLE_MASK"


# ---------------------------------------------------------------- camera angle
def test_angle_geometry_and_unknown_state():
    assert view_angle.classify({"solidity": 0.92})["camera_angle"] == "top_view"
    assert view_angle.classify({"solidity": 0.70})["camera_angle"] == "unknown"       # handheld: view not named
    assert view_angle.classify({"solidity": 0.83})["camera_angle"] == "unknown"       # overlap zone: no fake certainty
    assert view_angle.classify(None)["camera_angle"] == "unknown"
    assert view_angle.classify({"solidity": 0.70}, {"named_view": "side"})["camera_angle"] == "side_view"
    assert view_angle.classify({"solidity": 0.95}, {"named_view": "side"})["reason"] == "evidence_contradicts_geometry"


def test_side_views_never_reach_the_overhead_model():
    overhead = {"model_id": "top", "supported_camera_angles": ["top_view"], "unsupported_camera_angles": ["side_view"]}
    assert view_angle.compatible_models("top_view", [overhead]) == [overhead]
    for a in ("side_view", "front_view", "rear_view", "oblique_view", "unknown"):
        assert view_angle.compatible_models(a, [overhead]) == []


def test_the_preserved_kaggle_candidate_is_not_loadable_and_no_approved_model_exists():
    assert view_angle.approved_models() == []


# ---------------------------------------------------------------- tiers
def test_tier_good_limited_insufficient():
    good = tiers.assess({"validation_status": "READY", "long_side_px": 400, "calibration_available": True,
                         "segmentation_reliable": True, "camera_angle": "side_view"})
    assert good["tier"] == tiers.GOOD and "calibrated_regression" in good["eligible_methods"]
    limited = tiers.assess({"validation_status": "READY", "long_side_px": 400, "calibration_available": False})
    assert limited["tier"] == tiers.LIMITED and "calibration" in limited["missing_optional"]
    assert "ai_visual_estimate" in limited["eligible_methods"]
    far = tiers.assess({"validation_status": "INSUFFICIENT_FRAMING", "long_side_px": 213})
    assert far["tier"] == tiers.INSUFFICIENT and far["guidance"][0] == "MOVE_CLOSER" and far["eligible_methods"] == []


def test_missing_optional_inputs_never_invalidate_an_eligible_scan():
    t = tiers.assess({"validation_status": "READY", "long_side_px": 300, "calibration_available": False,
                      "depth_available": False, "camera_angle": "unknown"})
    assert t["tier"] == tiers.LIMITED and set(t["missing_optional"]) >= {"calibration", "depth", "camera_angle"}


def test_small_chicken_blur_and_multiple_chickens_are_insufficient_with_guidance():
    assert tiers.assess({"validation_status": "READY", "long_side_px": 100})["guidance"][0] == "MOVE_CLOSER"
    assert "HOLD_STEADY" in tiers.assess({"validation_status": "READY", "long_side_px": 300, "motion_blur": True})["guidance"]
    m = tiers.assess({"validation_status": "READY", "long_side_px": 300, "single_target": False})
    assert m["tier"] == tiers.INSUFFICIENT and "ONE_CHICKEN_AT_A_TIME" in m["guidance"]


def test_weight_problems_do_not_block_health_screening():
    assert tiers.assess({"validation_status": "INSUFFICIENT_FRAMING", "long_side_px": 90}, task="health")["tier"] != tiers.INSUFFICIENT
    assert tiers.assess({"validation_status": "NO_DETECTION"}, task="health")["tier"] == tiers.INSUFFICIENT


def test_verified_scale_is_good_even_if_the_framing_is_poor():
    t = tiers.assess({"validation_status": "INSUFFICIENT_FRAMING", "verified_scale": True})
    assert t["tier"] == tiers.GOOD and t["eligible_methods"] == ["scale_reading"]


def test_angle_advice_only_when_the_angle_is_known():
    base = {"validation_status": "READY", "long_side_px": 400, "calibration_available": False}
    assert "TRY_SIDE_VIEW" in tiers.assess({**base, "camera_angle": "top_view"})["guidance"]
    assert not {"TRY_SIDE_VIEW", "TRY_OVERHEAD"} & set(tiers.assess({**base, "camera_angle": "unknown"})["guidance"])
    assert "AVOID_ZOOM" in tiers.assess({**base, "digital_zoom": 3.0})["guidance"]


def test_guidance_texts_exist_for_every_code():
    from utils.user_messages import WEIGHT_HINTS
    for code in ("MOVE_CLOSER", "KEEP_WHOLE_CHICKEN_VISIBLE", "HOLD_STEADY", "TRY_SIDE_VIEW", "TRY_OVERHEAD", "AVOID_ZOOM"):
        msg, action = WEIGHT_HINTS[code]
        assert msg and action and len(action) < 80


# ---------------------------------------------------------------- weight selection
SCALE = {"kg": 2.134}


def test_verified_scale_and_user_weight_always_win_over_ai():
    s = select_with_provenance(None, SCALE, None, 1.5, True, tier="limited")
    assert (s["weight"], s["method"], s["approval_status"]) == (2.134, "scale_reading", "verified_measurement")
    assert select_with_provenance(2.2, SCALE, 1.9, 1.5)["method"] == "user_measured"


def test_provenance_matches_the_authoritative_selector():
    for args in ((None, SCALE, None, 1.5), (2.0, None, None, 1.5), (None, None, 1.7, 1.5), (None, None, None, 1.5),
                 (None, None, None, None)):
        assert select_with_provenance(*args)["method"] == select_weight(*args)["method"]


def test_ai_estimate_is_withheld_when_evidence_is_insufficient_and_never_defaulted():
    s = select_with_provenance(None, None, None, 1.5, True, tier="insufficient")
    assert s["weight"] is None and s["eligible"] is False and s["fallback_reason"] == "IMAGE_EVIDENCE_INSUFFICIENT"
    none = select_with_provenance(None, None, None, None, True, tier="limited")
    assert none["weight"] is None and none["fallback_reason"] == "NO_AI_ESTIMATE"        # provider outage: no substitute
    off = select_with_provenance(None, None, None, 1.5, False)
    assert off["weight"] is None and off["fallback_reason"] == "AI_ESTIMATE_DISABLED"


def test_provenance_records_every_required_field():
    s = select_with_provenance(None, None, None, 1.8, True, tier="limited", camera_angle="side_view",
                               calibration_available=False, model_version="phke+gemini-observer")
    for k in ("weight", "source", "method", "model_version", "camera_angle", "calibration_status", "quality_tier",
              "eligible", "fallback_reason", "approval_status", "skipped"):
        assert k in s
    assert s["approval_status"] == "unvalidated_estimate" and s["calibration_status"] == "unavailable"
    assert {x["source"] for x in s["skipped"]} >= {"calibrated", "uncalibrated_model", "experimental_model"}


def test_approved_angle_model_and_experimental_flag_ordering():
    app = {"kg": 2.0, "version": "v1"}
    exp = {"kg": 2.2, "version": "x"}
    assert select_with_provenance(None, None, None, 1.5, approved_uncalibrated=app, experimental=exp,
                                  experimental_enabled=True)["method"] == "angle_compatible_regression"
    assert select_with_provenance(None, None, None, 1.5, experimental=exp, experimental_enabled=True)["method"] == "experimental_regression"
    assert select_with_provenance(None, None, None, 1.5, experimental=exp)["method"] == "legacy_visual"   # flag off


def test_no_hardcoded_weight_or_distance_multiplier_in_new_modules():
    for f in ("scan_cv/roi.py", "scan_cv/distance_features.py", "scan_cv/view_angle.py", "services/scan_quality_tier.py"):
        tree = ast.parse(open(os.path.join(BACKEND, f), encoding="utf-8").read())
        nums = {n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)}
        assert not nums & {1.5, 2.13, 2.134, 1.2, 1.8}, (f, nums)
    src = open(os.path.join(BACKEND, "services", "weight_selection.py"), encoding="utf-8").read()
    assert "multiplier" not in src.lower() and "correction_factor" not in src.lower()


# ---------------------------------------------------------------- benchmark helpers
def test_consistency_and_accuracy_are_reported_separately():
    actual = {f"c{i}": 2.13 for i in range(6)}
    always = {k: 1.50 for k in actual}                                         # perfectly consistent, plainly wrong
    acc = bench.metrics(always, actual, 6, 0)
    assert acc["mape_pct"] == pytest.approx(29.58, abs=0.01) and acc["within_10pct"] == 0.0
    assert acc["max_abs_error_kg"] == pytest.approx(0.63)
    cons = bench.consistency({"a": [1.5, 1.5, 1.5], "b": [1.5, 1.5]})
    assert cons["mean_range_kg"] == 0 and cons["mean_cv_pct"] == 0              # consistency alone would look perfect


def test_rejected_chickens_stay_visible_in_coverage():
    m = bench.metrics({"a": 2.0, "b": 2.1, "c": 2.2}, {k: 2.1 for k in "abcdef"}, 6, 0)
    assert m["coverage"] == 0.5 and m["rejection_rate"] == 0.5


def test_benchmark_loco_never_trains_on_the_held_out_chicken():
    rows = [{"id": f"g{i}", "group": f"g{i}", "actual_kg": 2.0 + (0.5 if i == 0 else 0.0), "mask_aspect": 1.5 + i * 0.01,
             "mask_solidity": 0.9, "mask_box_fill": 0.65} for i in range(12)]
    p = bench.loco_preds(rows, ["mask_aspect"], "mean")
    assert p["g0"] == pytest.approx(2.0, rel=1e-6)           # the outlier's own 2.5 kg is not in its training set
    assert p["g1"] > 2.0                                        # ... but it is for everyone else


def test_benchmark_declares_d1_to_d8_and_states_blockers():
    src = open(os.path.join(BACKEND, "scripts", "benchmark_distance_consistency.py"), encoding="utf-8").read()
    for d in ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"):
        assert d in src.split('"""')[1]
    assert "NOT_EVALUABLE" in src and "blocker" in src


def test_benchmark_prompt_cannot_carry_the_label():
    from scripts import benchmark_weight_models as bm
    p = bm.build_prompt("primary_vision_baseline", {})
    bm.assert_prompt_leak_free(p, bench.ACTUAL_DISTANCE_TEST_KG)
    with pytest.raises(Exception):
        bm.assert_prompt_leak_free(p + " the chicken weighs 2.13 kg", 2.13)


# ---------------------------------------------------------------- fat / oil integration
def test_out_of_range_weight_is_not_extrapolated_into_fat_and_oil():
    low = fat_oil_engine.estimate_fat_oil(1.5, None, weight_source="experimental_predicted")
    assert low["status"] == "OUT_OF_SUPPORTED_RANGE" and low.get("estimated_oil_g") is None
    ok = fat_oil_engine.estimate_fat_oil(2.13, 0.0, weight_source="measured")
    assert ok["status"] == "OK" and ok["estimated_oil_ml"] == pytest.approx(ok["estimated_oil_g"] / 0.91, rel=0.02)
    prop = bench.fat_oil_propagation({"a": 1.5, "b": 2.2}, {"a": 2.13, "b": 2.13})
    assert prop["out_of_range_not_extrapolated"] == 1 and prop["chickens_with_both_estimates"] == 1


def test_gitignore_keeps_research_datasets_out_of_the_repository():
    root = os.path.dirname(BACKEND)
    assert "/backend/datasets/" in open(os.path.join(root, ".gitignore"), encoding="utf-8").read().splitlines()


# ---------------------------------------------------------------- service wiring (history / provider outage)
def test_effective_values_carry_provenance_and_withhold_the_guess_when_evidence_is_insufficient():
    from services.ai_prediction_service import AIPredictionService
    chicken = types.SimpleNamespace(measured_weight_kg=None, measured_oil_ml=None, calibrated_weight_kg=None,
                                    validation_status="INSUFFICIENT_FRAMING", weight_eligibility="INELIGIBLE",
                                    scale_px_per_cm=None, mask_features=None)
    pred = types.SimpleNamespace(estimated_weight=1.5, estimated_oil_ml=None, estimated_oil_g=None, oil_method=None,
                                 estimated_fat_g=None, fat_oil_estimate=None, health_screening="{}")
    v = AIPredictionService._effective_values(chicken, pred, {})
    assert v["effective_weight"] is None and v["weight_method"] is None          # the 1.50 guess is not shown
    assert v["weight_provenance"]["fallback_reason"] == "IMAGE_EVIDENCE_INSUFFICIENT"
    assert v["ai_visual_weight_kg"] == 1.5                                          # but it stays stored for research
    assert v["weight_status"]["available"] is False
    ready = types.SimpleNamespace(**{**chicken.__dict__, "validation_status": "READY", "weight_eligibility": None})
    v2 = AIPredictionService._effective_values(ready, pred, {})
    assert v2["weight_method"] == "legacy_visual" and v2["weight_provenance"]["quality_tier"] == "limited"
    assert v2["weight_provenance"]["approval_status"] == "unvalidated_estimate"
    scale = {"scale_reading": {"status": "SUGGESTED", "suggested_weight_kg": 2.134, "price_check": True}}
    v3 = AIPredictionService._effective_values(ready, pred, scale)
    assert v3["effective_weight"] == pytest.approx(2.134) and v3["weight_method"] == "scale_reading"


# ---------------------------------------------------------------- ROI from stored detection (no second detection)
def test_roi_from_stored_box_and_outline_needs_no_detector(monkeypatch):
    import scan_cv.pipeline as pipeline
    monkeypatch.setattr(pipeline, "analyze", lambda *a, **k: (_ for _ in ()).throw(AssertionError("detector must not run")))
    img, mask, box = _scene()
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cnts, key=cv2.contourArea).reshape(-1, 2)
    seg = {"contour_norm": [[float(x) / 600, float(y) / 400] for x, y in c]}
    center = {"x": box["x"] + box["width"] / 2, "y": box["y"] + box["height"] / 2, "width": box["width"], "height": box["height"]}
    stored = roi.from_stored(img, center, seg)
    live = roi.extract_roi(img, box, mask, anchor="topleft")
    assert stored["geometry"]["crop_box_original"] == live["geometry"]["crop_box_original"]
    assert stored["background_removed"] is True
    assert (stored["roi_mask"] ^ live["roi_mask"]).mean() < 0.01              # outline round-trip, not a new segmentation


def test_observer_outage_is_reported_unavailable_never_as_an_estimate(monkeypatch):
    import utils.health_observation as ho
    monkeypatch.setattr(ho, "observe_chickens", lambda crops, notes=None: ([None], {"failed": True, "requests": 0, "providers": []}))
    r = bench.observe_once(b"x", 2.13)
    assert r["status"] == "UNAVAILABLE" and "kg" not in r
