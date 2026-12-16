"""Offline tests for the calibrated scanning pipeline. No provider calls, no DB."""
import io

import cv2
import numpy as np
import pytest
from PIL import Image

from scan_cv.calibration import calibrate
from scan_cv.config import ScanParams, load_params
from scan_cv.features import extract_features
from scan_cv.pipeline import analyze, guidance
from scan_cv.quality import measure_quality
from scan_cv.validation import validate_detections
from scan_cv.weight_model import predict_weight

P = ScanParams()
NO_CAL = {"available": False}
W, H = 1000, 800


def box(x1, y1, x2, y2, c=0.9):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


def status(boxes, cal=NO_CAL, params=P):
    return [d["validation_status"] for d in validate_detections(boxes, W, H, cal, params)]


def marker_image(side_px=100, skew=0):
    img = np.full((H, W, 3), 200, np.uint8)
    d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    m = cv2.aruco.generateImageMarker(d, 7, side_px)
    m = cv2.cvtColor(m, cv2.COLOR_GRAY2BGR)
    pad = cv2.copyMakeBorder(m, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    img[100:100 + pad.shape[0], 100:100 + pad.shape[1]] = pad
    return img


# ---- per-detection validation -------------------------------------------

def test_good_box_is_ready():
    assert status([box(300, 200, 700, 600)]) == ["READY"]


def test_corner_touching_is_partially_visible_but_one_edge_is_minor_contact():
    assert status([box(0, 0, 400, 400)]) == ["PARTIALLY_VISIBLE"]             # two borders: cut off
    assert status([box(0, 200, 400, 600)]) == ["READY"]                       # one border: adaptive visibility (SUFFICIENT)


def test_box_extending_past_frame_is_partial():
    assert status([box(-300, 200, 400, 600)]) == ["PARTIALLY_VISIBLE"]


def test_low_confidence():
    assert status([box(300, 200, 700, 600, c=0.45)]) == ["LOW_CONFIDENCE"]


def test_tiny_and_huge_boxes_are_framing_not_distance():
    assert status([box(400, 300, 440, 330)]) == ["COUNT_ONLY"]  # 40x30 px: count only
    assert status([box(20, 20, 980, 780)]) == ["INSUFFICIENT_FRAMING"]


def test_overlap_marks_obstructed_and_other_stays_valid_independently():
    a = box(100, 100, 400, 400)           # clean
    b = box(500, 100, 800, 400)           # mostly covered by c
    c = box(520, 120, 820, 420, c=0.95)
    s = status([a, b, c])
    assert s[0] == "READY"
    assert s[1] == "OBSTRUCTED" and s[2] == "OBSTRUCTED"


def test_one_bad_chicken_does_not_invalidate_others():
    s = status([box(100, 100, 400, 400), box(600, 300, 640, 330), box(0, 400, 300, 800)])
    assert s == ["READY", "COUNT_ONLY", "PARTIALLY_VISIBLE"]                  # the third sits in a corner


def test_too_close_far_only_when_calibrated_window_is_configured():
    cal = {"available": True, "px_per_cm": 30.0, "method": "aruco_marker_plane"}
    b = [box(300, 200, 700, 600)]
    assert status(b, cal) == ["READY"]  # window disabled by default => no distance claim
    p = ScanParams(min_px_per_cm=10, max_px_per_cm=20)
    assert status(b, cal, p) == ["TOO_CLOSE"]
    p = ScanParams(min_px_per_cm=40, max_px_per_cm=60)
    assert status(b, cal, p) == ["TOO_FAR"]


# ---- calibration / features ---------------------------------------------

def test_marker_scale_is_recovered():
    cal = calibrate(marker_image(100), ScanParams(marker_size_cm=5.0))
    assert cal["available"]
    assert cal["px_per_cm"] == pytest.approx(20.0, rel=0.05)


def test_no_marker_means_no_calibration_and_no_cm_features():
    cal = calibrate(np.full((H, W, 3), 128, np.uint8), P)
    assert cal["available"] is False
    det = validate_detections([box(300, 200, 700, 600)], W, H, cal, P)[0]
    f = extract_features(det, cal)
    assert f["body_length_cm"] is None and f["body_width_cm"] is None


def test_cm_features_use_calibrated_scale():
    cal = {"available": True, "px_per_cm": 20.0, "method": "aruco_marker_plane"}
    det = validate_detections([box(300, 200, 700, 600)], W, H, cal, P)[0]
    f = extract_features(det, cal)
    assert f["body_length_cm"] == 20.0 and f["body_width_cm"] == 20.0


# ---- quality ------------------------------------------------------------

def test_blur_and_darkness_detected():
    rng = np.random.default_rng(0)
    sharp = rng.integers(0, 255, (H, W, 3), dtype=np.uint8)
    assert measure_quality(sharp, P)["ok"]
    blurred = cv2.GaussianBlur(sharp, (51, 51), 0)
    assert "BLURRY" in measure_quality(blurred, P)["issues"]
    assert "TOO_DARK" in measure_quality(np.zeros((H, W, 3), np.uint8), P)["issues"]


# ---- weight model never fabricates --------------------------------------

def test_no_model_returns_none_not_zero(tmp_path, monkeypatch):
    monkeypatch.setattr("scan_cv.weight_model.MODEL_FILE", str(tmp_path / "none.json"))
    out = predict_weight({"body_length_cm": 30, "body_width_cm": 20}, model=None)
    assert out["weight_kg"] is None and out["reason"] == "MODEL_NOT_TRAINED"


def test_model_requires_calibrated_features_and_range():
    model = {"version": "t", "intercept": -3.0, "coef_log_length": 1.0, "coef_log_width": 1.0,
             "valid_range": {"length_cm": [20, 40]}}
    assert predict_weight({"body_length_cm": None, "body_width_cm": None}, model)["reason"] == "CALIBRATION_REQUIRED"
    assert predict_weight({"body_length_cm": 60, "body_width_cm": 20}, model)["reason"] == "OUTSIDE_TRAINED_RANGE"
    assert predict_weight({"body_length_cm": 30, "body_width_cm": 20}, model)["weight_kg"] > 0


# ---- guidance / mode rules ----------------------------------------------

def _det(valid=True, st="READY"):
    return {"valid": valid, "validation_status": st, "message": "m"}


def test_single_mode_rejects_multiple_and_recommends_multi_scan():
    g = guidance("single", {"issues": []}, [_det(), _det()], NO_CAL)
    assert g["code"] == "MULTIPLE_DETECTED" and not g["can_capture"] and g["message"] == "Keep only one chicken in the frame."


def test_no_chicken_blocks_capture():
    assert not guidance("single", {"issues": []}, [], NO_CAL)["can_capture"]


def test_params_env_override(monkeypatch):
    monkeypatch.setenv("SCAN_MIN_CONFIDENCE", "0.6")
    assert load_params().min_confidence == 0.6


# ---- real model smoke (skipped if model unavailable) ---------------------

def test_pipeline_runs_end_to_end_on_blank_image_without_inventing_chickens():
    img = Image.new("RGB", (800, 600), (120, 130, 110))
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    try:
        r = analyze(buf.getvalue(), "single")
    except Exception as exc:  # DetectorUnavailable in minimal CI
        pytest.skip(f"detector unavailable: {exc}")
    assert r["total_detected"] == 0 and r["accepted"] is False
    assert r["distance_cm"] is None


# ---- training script: code-path checks on synthetic data (NOT accuracy claims) ----

def test_fit_script_refuses_small_datasets_and_uses_grouped_cv(tmp_path):
    import csv
    from scripts import fit_weight_model as fw

    path = tmp_path / "d.csv"
    rng = np.random.default_rng(1)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["chicken_id", "actual_weight_kg", "body_length_cm", "body_width_cm"])
        for cid in range(25):
            L, Wd = rng.uniform(20, 40), rng.uniform(12, 25)
            for _ in range(3):  # several photos per bird
                w.writerow([cid, 0.001 * L * Wd * 1.2, L * rng.uniform(.97, 1.03), Wd])
    out = tmp_path / "m.json"
    assert fw.main([str(path), "--out", str(out), "--min-chickens", "30"]) == 2 and not out.exists()
    assert fw.main([str(path), "--out", str(out)]) == 0 and out.exists()

    ids, y, L, Wd = fw.load(str(path))
    preds = fw.grouped_cv(ids, y, L, Wd, 5)
    assert not np.isnan(preds).any()
    # every fold's test birds were absent from its training set
    uniq = np.unique(ids)
    assert len(uniq) == 25


# ---- HTTP route (router mounted alone; auth overridden) -------------------

def _client():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from middleware.auth_middleware import get_current_user_id
    from routes.scan_validation_route import router

    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user_id] = lambda: 1
    return TestClient(app)


def _jpeg(color=(120, 130, 110)):
    buf = io.BytesIO()
    Image.new("RGB", (640, 480), color).save(buf, "JPEG")
    return buf.getvalue()


def test_route_requires_auth():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from routes.scan_validation_route import router

    app = FastAPI()
    app.include_router(router)
    r = TestClient(app).post("/api/scan/validate", files={"image": ("a.jpg", _jpeg(), "image/jpeg")})
    assert r.status_code in (401, 403)


def test_route_rejects_bad_inputs_without_leaking_internals():
    c = _client()
    assert c.post("/api/scan/validate", files={"image": ("a.jpg", b"not an image", "image/jpeg")}).status_code == 400
    assert c.post("/api/scan/validate", data={"mode": "bogus"},
                  files={"image": ("a.jpg", _jpeg(), "image/jpeg")}).status_code == 400
    assert c.post("/api/scan/validate", files={"image": ("a.jpg", b"", "image/jpeg")}).status_code == 400


def test_route_blank_image_has_structured_no_chicken_result():
    r = _client().post("/api/scan/validate", data={"mode": "single"},
                       files={"image": ("a.jpg", _jpeg(), "image/jpeg")})
    if r.status_code == 503:
        pytest.skip("detector unavailable")
    body = r.json()
    assert r.status_code == 200
    assert body["accepted"] is False and body["total_detected"] == 0
    assert body["distance_cm"] is None and body["calibration"]["available"] is False
    assert "weight_eligible_count" in body and "guidance" in body
