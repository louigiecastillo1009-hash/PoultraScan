"""The downloaded PIO candidate: integrity, contract and loading through the application's switch.
Skipped when the (git-ignored) weights are not present. These tests do not measure accuracy; see docs/PIO_MODEL_EVALUATION.md."""
import hashlib
import json
import os

import numpy as np
import pytest

from scan_cv import detector
from scan_cv.config import ScanParams

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CAND_DIR = os.path.join(BACKEND, "models", "candidates")
ONNX = os.path.join(CAND_DIR, "poultryscan_pio_yolo_v1.onnx")
META = os.path.join(CAND_DIR, "poultryscan_pio_yolo_v1_metadata.json")
LEGACY = os.path.join(BACKEND, "models", "chicken_counter.onnx")

pytestmark = pytest.mark.skipif(not (os.path.exists(ONNX) and os.path.exists(META)), reason="candidate artifacts not present")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture
def candidate_env(monkeypatch):
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", False)
    monkeypatch.setattr(detector, "MODEL_PATH", LEGACY)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", ONNX)
    detector.reset()
    yield
    detector.reset()


def test_onnx_hash_matches_the_recorded_metadata():
    meta = json.load(open(META, encoding="utf-8"))
    assert sha(ONNX) == meta["artifact_sha256"]["poultryscan_pio_yolo_v1.onnx"]
    assert meta["run_mode"] == "full" and meta["epochs_completed"] == 50          # not the one-epoch smoke export
    assert meta["classes"] == {"0": "chicken"} or meta["classes"] == {"0": "item"}


def test_candidate_is_not_the_legacy_model():
    assert sha(ONNX) != sha(LEGACY)


def test_contract_is_the_one_the_application_and_browser_decode(candidate_env):
    detector._get_model()
    info = detector.model_info(with_hash=True)
    assert info["mode"] == "candidate" and info["fallback_reason"] is None
    assert info["version"] == "v1" and info["sha256"] == sha(ONNX)
    assert detector._input_size == 640 and detector._layout == "channels_first" and detector._class_index == 0


def test_candidate_runs_through_the_real_detect_path(candidate_env):
    image = np.full((480, 640, 3), 127, np.uint8)                                   # a blank grey photo
    boxes = detector.detect(image, ScanParams())
    assert isinstance(boxes, list) and len(boxes) <= ScanParams().max_detections
    assert detector.model_info()["mode"] == "candidate"


def test_unsetting_the_switch_returns_to_the_existing_detector(candidate_env, monkeypatch):
    detector._get_model()
    assert detector.model_info()["mode"] == "candidate"
    monkeypatch.delenv("CHICKEN_DETECTOR_MODEL")
    detector.reset()
    detector._get_model()
    info = detector.model_info(with_hash=True)
    assert info["mode"] == "legacy" and info["sha256"] == sha(LEGACY)
