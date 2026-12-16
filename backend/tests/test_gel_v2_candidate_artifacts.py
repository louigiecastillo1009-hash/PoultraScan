"""The GEL-assisted V2 candidate (trained on Kaggle, EXPERIMENTAL, NOT approved): integrity, contract, isolation and loading through the application's switch.

Skipped when the (git-ignored) weights are not present. Detection checks use a small seeded sample of the local validation list and only assert coarse sanity bounds;
accuracy is measured by scripts/evaluate_gel_v2.py (see docs/gel_v2/GEL_V2_MODEL_EVALUATION.md), never by this file.
"""
import collections
import hashlib
import json
import os
import random

import cv2
import numpy as np
import pytest

from scan_cv import detector
from scan_cv.config import ScanParams

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CAND_DIR = os.path.join(BACKEND, "models", "candidates")
ONNX = os.path.join(CAND_DIR, "poultryscan_gel_yolo_v2.onnx")
META = os.path.join(CAND_DIR, "poultryscan_gel_yolo_v2_metadata.json")
SUMS = os.path.join(CAND_DIR, "SHA256SUMS.txt")
LEGACY = os.path.join(BACKEND, "models", "chicken_counter.onnx")
PIO = os.path.join(CAND_DIR, "poultryscan_pio_yolo_v1.onnx")
PREP = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental")

pytestmark = pytest.mark.skipif(not (os.path.exists(ONNX) and os.path.exists(META)), reason="GEL V2 candidate artifacts not present")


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


def test_every_file_in_the_extracted_checksum_manifest_matches():
    for line in open(SUMS, encoding="utf-8"):
        digest, name = line.split(None, 1)
        assert sha(os.path.join(CAND_DIR, name.strip().lstrip("*"))) == digest, name


def test_metadata_describes_a_finished_full_run_and_does_not_claim_approval():
    m = json.load(open(META, encoding="utf-8"))
    assert m["run_mode"] == "full" and m["epochs_completed_in_this_run"] == 50
    assert m["init"] == "C_coco" and m["seed"] == 42
    assert "NOT approved" in m["status"] and "NOT activated" in m["status"]
    assert m["onnx_contract"]["input_shape"] == [1, 3, 640, 640] and m["onnx_contract"]["output_shape"] == [1, 5, 8400]
    assert m["pytorch_onnx_identical_counts"]["identical"] == m["pytorch_onnx_identical_counts"]["checked"]


def test_candidate_is_distinct_from_both_existing_detectors():
    assert sha(ONNX) not in {sha(LEGACY), sha(PIO)}


def test_not_active_unless_explicitly_requested(monkeypatch):
    for var in ("CHICKEN_DETECTOR_MODEL", "CHICKEN_DETECTOR_CANDIDATE_PATH", "SCAN_DETECTOR_MODEL"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", False)
    monkeypatch.setattr(detector, "MODEL_PATH", LEGACY)
    detector.reset()
    detector._get_model()
    info = detector.model_info(with_hash=True)
    detector.reset()
    assert info["mode"] == "legacy" and info["sha256"] == sha(LEGACY)


def test_correct_model_identification_and_contract(candidate_env):
    detector._get_model()
    info = detector.model_info(with_hash=True)
    assert info["mode"] == "candidate" and info["fallback_reason"] is None
    assert info["file"] == "poultryscan_gel_yolo_v2.onnx" and info["version"] == "gel-v2-experimental" and info["sha256"] == sha(ONNX)
    assert detector._input_size == 640 and detector._layout == "channels_first" and detector._class_index == 0


def test_a_missing_gel_v2_file_is_reported_not_passed_off_as_the_candidate(monkeypatch, tmp_path):
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", False)
    monkeypatch.setattr(detector, "MODEL_PATH", LEGACY)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(tmp_path / "poultryscan_gel_yolo_v2.onnx"))
    detector.reset()
    detector._get_model()
    info = detector.model_info()
    detector.reset()
    assert info["mode"] == "legacy" and "missing" in info["fallback_reason"]          # evaluators read mode/fallback_reason and abort on this


def test_a_truncated_gel_v2_file_is_rejected_loudly(monkeypatch, tmp_path):
    bad = tmp_path / "poultryscan_gel_yolo_v2.onnx"
    bad.write_bytes(open(ONNX, "rb").read()[:100_000])
    monkeypatch.setattr(detector, "EXPLICIT_OVERRIDE", False)
    monkeypatch.setattr(detector, "MODEL_PATH", LEGACY)
    monkeypatch.setenv("CHICKEN_DETECTOR_MODEL", "candidate")
    monkeypatch.setenv("CHICKEN_DETECTOR_CANDIDATE_PATH", str(bad))
    detector.reset()
    detector._get_model()
    info = detector.model_info()
    detector.reset()
    assert info["mode"] == "legacy" and info["fallback_reason"] and "candidate rejected" in info["fallback_reason"]


def _sample():
    by = collections.defaultdict(list)
    for ln in open(os.path.join(PREP, "val_selection.txt")):
        ln = ln.strip()
        if not ln:
            continue
        img = (PREP + "/" + ln[2:]).replace(chr(92), "/")
        lab = img.replace("/images/", "/labels/").rsplit(".", 1)[0] + ".txt"
        n = sum(1 for x in open(lab) if len(x.split()) == 5)
        by["0" if n == 0 else "1-6" if n <= 6 else ">6"].append((img, n))
    rng = random.Random(3)
    return {k: rng.sample(sorted(by[k]), q) for k, q in (("0", 8), ("1-6", 24), (">6", 10))}


@pytest.mark.skipif(not os.path.exists(os.path.join(PREP, "val_selection.txt")), reason="prepared dataset not present")
def test_real_detect_path_zero_one_to_six_and_more_than_six_birds(candidate_env):
    s = _sample()
    p = ScanParams()
    empty_hits = sum(1 for img, _ in s["0"] if detector.detect(cv2.imread(img), p))
    mid = [(n, len(detector.detect(cv2.imread(img), p))) for img, n in s["1-6"]]
    many = [len(detector.detect(cv2.imread(img), p)) for img, _ in s[">6"]]
    assert detector.model_info()["mode"] == "candidate"
    assert empty_hits <= 2                                                         # measured 1/8 (an empty-frame timestamp overlay)
    assert np.mean([abs(n - k) <= 1 for n, k in mid]) >= 0.70                      # measured 20/24 within one bird
    assert np.mean([k > ScanParams().max_group_size for k in many]) >= 0.90         # crowds are not squeezed down to six
    assert max(many) <= ScanParams().max_detections                               # the existing 50-box application cap still applies


def test_rollback_to_the_existing_detector(candidate_env, monkeypatch):
    detector._get_model()
    assert detector.model_info()["mode"] == "candidate"
    monkeypatch.delenv("CHICKEN_DETECTOR_MODEL")
    detector.reset()
    detector._get_model()
    info = detector.model_info(with_hash=True)
    assert info["mode"] == "legacy" and info["sha256"] == sha(LEGACY)
