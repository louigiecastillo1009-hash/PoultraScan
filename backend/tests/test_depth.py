"""Depth feature maths on synthetic maps + safe degradation. Says nothing about real depth quality."""
import numpy as np

from scan_cv import depth


def _scene():
    d = np.full((120, 160), 0.2, np.float32)
    mask = np.zeros((120, 160), bool)
    mask[30:90, 40:120] = True
    yy, xx = np.mgrid[0:120, 0:160]
    dome = 0.6 + 0.3 * np.exp(-(((yy - 60) / 25.0) ** 2 + ((xx - 80) / 35.0) ** 2))
    d[mask] = dome[mask]
    return d, mask


def test_features_are_relative_and_flagged_not_metric():
    d, mask = _scene()
    f = depth.depth_features(d, mask)
    assert f["available"] and f["metric"] is False and "relative_not_metric" in f["limitations"]
    assert f["foreground_background_separation"] > 0.3          # chicken is nearer than its surroundings
    assert f["relative_depth_spread"] > 0 and f["mask_pixels"] == int(mask.sum())


def test_flat_depth_has_no_spread():
    d, mask = _scene()
    flat = np.full_like(d, 0.5)
    assert depth.depth_features(flat, mask)["relative_depth_spread"] == 0


def test_tiny_or_mismatched_mask_is_unavailable_not_zero():
    d, mask = _scene()
    tiny = np.zeros_like(mask); tiny[10:12, 10:12] = True
    assert depth.depth_features(d, tiny)["reason"] == "MASK_TOO_SMALL_FOR_DEPTH"
    assert depth.depth_features(d, mask[:50])["reason"] == "MASK_SHAPE_MISMATCH"
    assert depth.depth_features(d, tiny)["features"] is None


def test_disabled_by_default_and_never_raises(monkeypatch):
    monkeypatch.delenv("DEPTH_ESTIMATION_ENABLED", raising=False)
    img = np.zeros((50, 50, 3), np.uint8)
    assert depth.estimate(img, np.ones((50, 50), bool))["reason"] == "DEPTH_DISABLED"
    monkeypatch.setenv("DEPTH_ESTIMATION_ENABLED", "true")
    assert depth.estimate(img, None)["reason"] == "NO_MASK"
    monkeypatch.setattr(depth, "MODEL_FILE", "does-not-exist.onnx")
    monkeypatch.setattr(depth, "_session", lambda path=None: (_ for _ in ()).throw(FileNotFoundError()))
    assert depth.estimate(img, np.ones((50, 50), bool))["reason"] == "DEPTH_MODEL_MISSING"


def test_input_size_is_a_bounded_multiple_of_14(monkeypatch):
    for raw in ("252", "9999", "10", "abc"):
        monkeypatch.setenv("DEPTH_INPUT_SIZE", raw)
        s = depth.input_size()
        assert s % 14 == 0 and 112 <= s <= 518


def test_real_model_output_matches_original_resolution_if_present():
    import os, pytest
    if not os.path.isfile(depth.MODEL_FILE):
        pytest.skip("model file not downloaded")
    img = (np.random.default_rng(0).random((90, 140, 3)) * 255).astype(np.uint8)
    out = depth.depth_map(img, size=126)
    assert out.shape == (90, 140) and out.dtype == np.float32 and 0 <= out.min() and out.max() <= 1
    depth.release()
