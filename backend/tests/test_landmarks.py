import json

from scan_cv import landmarks as lm


def test_no_model_means_unavailable_never_invented(monkeypatch):
    monkeypatch.setenv("ANATOMICAL_LANDMARKS_ENABLED", "true")
    monkeypatch.delenv("LANDMARK_MODEL_PATH", raising=False)
    out = lm.detect(None)
    assert out["available"] is False and out["reason"] == "NO_COMPATIBLE_MODEL" and out["landmarks"] is None


def test_disabled_by_default(monkeypatch):
    monkeypatch.delenv("ANATOMICAL_LANDMARKS_ENABLED", raising=False)
    assert lm.detect(None)["reason"] == "LANDMARKS_DISABLED"


def test_model_needs_chicken_specific_documented_sidecar(tmp_path):
    onnx = tmp_path / "m.onnx"
    onnx.write_bytes(b"x")
    assert lm.model_status(str(onnx))["reason"] == "MODEL_METADATA_MISSING"
    (tmp_path / "m.onnx.json").write_text(json.dumps({"species": "human", "keypoints": ["a"], "licence": "x", "dataset": "y"}))
    assert lm.model_status(str(onnx))["reason"] == "MODEL_NOT_CHICKEN_SPECIFIC"
    (tmp_path / "m.onnx.json").write_text(json.dumps({"species": "chicken", "keypoints": ["head"], "licence": "x"}))
    assert lm.model_status(str(onnx))["reason"] == "MODEL_METADATA_INCOMPLETE"
    (tmp_path / "m.onnx.json").write_text(json.dumps({"species": "chicken", "keypoints": ["head"], "licence": "x", "dataset": "y"}))
    assert lm.model_status(str(onnx))["available"]


def test_landmarks_outside_image_are_invisible_and_block_dependent_measurements():
    out = lm.validate_landmarks({"head": {"x": 10, "y": 20, "score": 0.9}, "tail": {"x": 999, "y": 5},
                                 "neck": {"x": float("nan"), "y": 1}}, 100, 100, 7, ["head", "tail", "neck", "hip"])
    assert out["chicken_id"] == 7 and out["points"]["head"]["visible"]
    for name in ("tail", "neck", "hip"):
        assert out["points"][name]["x"] is None and not out["points"][name]["visible"]
    assert lm.needs(out, ["head", "tail"]) == ["tail"]
