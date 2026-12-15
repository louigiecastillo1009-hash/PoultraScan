"""Controlled detector switching: legacy by default, candidate on request, validation, fallback and rollback.
Uses the real production ONNX plus tiny synthetic ONNX graphs. Nothing here measures detection accuracy."""
import json
import os
import shutil

import numpy as np
import onnx
import pytest
from onnx import TensorProto, helper

from scan_cv import detector
from scan_cv.config import ScanParams

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LEGACY = os.path.join(BACKEND, "models", "chicken_counter.onnx")


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.delenv("CHICKEN_DETECTOR_MODEL", raising=False)
    monkeypatch.delenv("CHICKEN_DETECTOR_CANDIDATE_PATH", raising=False)
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", False)
    monkeypatch.setattr(detector, "MODEL_PATH", LEGACY)
    detector.reset()
    yield
    detector.reset()


def constant_model(path, out_shape, values=None, in_shape=(1, 3, 640, 640)):
    """An ONNX whose output is a fixed tensor (the input is ignored): a stand-in for 'some other detector export'."""
    data = np.zeros(out_shape, np.float32) if values is None else values
    node = helper.make_node("Constant", [], ["out"], value=helper.make_tensor("v", TensorProto.FLOAT, data.shape, data.flatten().tolist()))
    graph = helper.make_graph([node], "g", [helper.make_tensor_value_info("images", TensorProto.FLOAT, list(in_shape))],
                              [helper.make_tensor_value_info("out", TensorProto.FLOAT, list(out_shape))])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
    model.ir_version = 8
    onnx.save(model, path)
    return path


def test_default_is_the_existing_detector():
    detector._get_model()
    info = detector.model_info()
    assert info["mode"] == "legacy" and info["file"] == "chicken_counter.onnx" and info["fallback_reason"] is None
    assert detector._layout == "channels_first" and detector._input_size == 640


def test_candidate_request_without_a_path_stays_on_legacy_and_says_why(monkeypatch):
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    detector._get_model()
    info = detector.model_info()
    assert info["mode"] == "legacy" and "CHICKEN_DETECTOR_CANDIDATE_PATH" in info["fallback_reason"] and info["requested"] == "candidate"


def test_missing_candidate_file_falls_back(monkeypatch, tmp_path):
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(tmp_path / "nope.onnx"))
    detector._get_model()
    assert detector.model_info()["mode"] == "legacy" and "missing" in detector.model_info()["fallback_reason"]


def test_valid_candidate_is_used_and_reports_its_version(monkeypatch, tmp_path):
    cand = tmp_path / "cand.onnx"
    shutil.copyfile(LEGACY, cand)
    (tmp_path / "cand_metadata.json").write_text(json.dumps({"version": "v-test", "chicken_class_index": 0}))
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(cand))
    detector._get_model()
    info = detector.model_info(with_hash=True)
    assert info["mode"] == "candidate" and info["version"] == "v-test" and len(info["sha256"]) == 64 and info["fallback_reason"] is None


@pytest.mark.parametrize("out_shape,in_shape", [((1, 3, 64, 64), (1, 3, 640, 640)),      # unrecognised output layout
                                                ((1, 5, 8400), (1, 3, 640, 480)),         # non-square input
                                                ((1, 5, 8400), (1, 1, 640, 640))])        # not 3-channel
def test_incompatible_candidate_is_rejected_and_legacy_keeps_working(monkeypatch, tmp_path, out_shape, in_shape):
    cand = constant_model(str(tmp_path / "bad.onnx"), out_shape, in_shape=in_shape)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", cand)
    detector._get_model()
    info = detector.model_info()
    assert info["mode"] == "legacy" and "rejected" in info["fallback_reason"]
    assert detector.detect(np.full((300, 400, 3), 128, np.uint8), ScanParams()) is not None


def test_corrupt_candidate_file_falls_back(monkeypatch, tmp_path):
    bad = tmp_path / "corrupt.onnx"
    bad.write_bytes(b"not an onnx file")
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(bad))
    detector._get_model()
    assert detector.model_info()["mode"] == "legacy"


def test_rollback_is_just_unsetting_the_switch(monkeypatch, tmp_path):
    cand = tmp_path / "cand.onnx"
    shutil.copyfile(LEGACY, cand)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(cand))
    detector._get_model()
    assert detector.model_info()["mode"] == "candidate"
    monkeypatch.delenv("CHICKEN_DETECTOR_MODEL")
    detector.reset()
    detector._get_model()
    assert detector.model_info()["mode"] == "legacy"


def test_unknown_mode_value_means_legacy(monkeypatch):
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "yolo-latest")
    assert detector.requested_mode() == "legacy"


def test_explicit_model_path_override_still_wins(monkeypatch, tmp_path):
    other = tmp_path / "other.onnx"
    shutil.copyfile(LEGACY, other)
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", True)
    monkeypatch.setattr(detector, "MODEL_PATH", str(other))
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    detector._get_model()
    assert detector.model_info()["mode"] == "override"


def test_end_to_end_export_is_decoded_through_the_real_detect_path(monkeypatch, tmp_path):
    """A candidate with a (1, 300, 6) NMS-ed output: x1 y1 x2 y2 score class in letterboxed pixels."""
    out = np.zeros((1, 300, 6), np.float32)
    out[0, 0] = [160, 160, 320, 480, 0.92, 0]          # one chicken in the 640 x 640 letterboxed frame
    out[0, 1] = [400, 100, 440, 140, 0.30, 0]          # weak
    cand = constant_model(str(tmp_path / "e2e.onnx"), out.shape, out)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", cand)
    image = np.full((640, 640, 3), 120, np.uint8)       # square image: scale 1, no padding
    boxes = detector.detect(image, ScanParams())
    assert detector.model_info()["mode"] == "candidate" and detector._layout == "end_to_end"
    assert len(boxes) == 1
    b = boxes[0]
    assert (b["x1"], b["y1"], b["x2"], b["y2"]) == pytest.approx((160, 160, 320, 480), abs=1e-3) and b["confidence"] == pytest.approx(0.92, abs=1e-4)


def test_end_to_end_boxes_map_back_through_letterbox_padding(monkeypatch, tmp_path):
    out = np.zeros((1, 300, 6), np.float32)
    out[0, 0] = [100, 200, 300, 400, 0.9, 0]            # letterboxed pixels of a 1280 x 640 photo (scale .5, pad_y 160)
    cand = constant_model(str(tmp_path / "e2e2.onnx"), out.shape, out)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", cand)
    b = detector.detect(np.full((640, 1280, 3), 120, np.uint8), ScanParams())[0]
    assert (b["x1"], b["y1"], b["x2"], b["y2"]) == pytest.approx((200, 80, 600, 480), abs=2)
