"""Tests for the GEL V2 tooling: pre-registered decision logic, counting evaluator, rule file integrity. No dataset or model needed."""
import os
import sys

import numpy as np
import pytest

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(BACKEND, "scripts"))
sys.path.insert(0, os.path.join(BACKEND, "training", "gel_v2"))

import count_eval  # noqa: E402
import evaluate_gel_v2 as ev  # noqa: E402


def cfg(f1, recall, precision, exact=0.3, false_over=0.03, over=0.9, empty=3, dups=2):
    return {"cfg": {}, "precision": precision, "recall": recall, "f1": f1, "mAP50": 0.5, "mAP50_95": 0.3, "dups": dups, "exact_1to6": exact, "false_over": false_over,
            "over_detected": over, "empty_hits": empty, "empty_n": 8, "mae": 5, "bias": -1, "exact_all": 0.2, "fp": 10, "missed": 100}


def dumps(v2_latency=150, v2_rss=120, size=11.7):
    d = {}
    for label, lat, rss, mb in (("original", 144, 99, 11.7), ("pio_v1", 151, 128, 11.7), ("gel_v2", v2_latency, v2_rss, size)):
        d[(label, "test")] = {"latency_ms": {"production/0.5": {"median": lat}}, "peak_rss_mb": rss, "model": {"size_mb": mb}}
    return d


def metrics(v2):
    base = cfg(0.675, 0.52, 0.96)
    return {"original": cfg(0.29, 0.18, 0.79), "pio_v1": {"frozen": base, "default": base}, "gel_v2": {"frozen": v2, "default": v2}} | {"original": {"frozen": base, "default": base}}


RULE = ev.rule()
VAL_OK = {"precision": 0.90, "recall": 0.72, "f1": 0.80, "exact_count_1to6": 0.62, "negative_images_with_any_detection": "2/8"}


def test_rule_file_frozen_and_parses():
    assert RULE["status"] == "frozen" and RULE["version"] == 1
    assert RULE["guards_on_gel_heldout_test"]["f1_min_delta_vs_pio_v1"] == 0.03


def test_better_model_without_smartphone_evidence_is_limited_domain_not_approved():
    v2 = cfg(0.74, 0.62, 0.95, exact=0.40, false_over=0.03, over=0.92, empty=2, dups=1)
    out = ev.decide(metrics(v2), dumps(), None, RULE, val_counts=VAL_OK)
    assert out["decision"] == "EXPERIMENTAL - LIMITED DOMAIN IMPROVEMENT"
    assert out["guards_held_count"] == "8/8"
    assert "pio_test" in out["evidence_missing_for_decision"]


def test_regression_is_rejected():
    v2 = cfg(0.60, 0.45, 0.93)                      # worse than V1 on F1 and recall
    assert ev.decide(metrics(v2), dumps(), None, RULE, val_counts=VAL_OK)["decision"] == "REJECTED"


def test_resource_guard_rejects_even_when_accurate():
    v2 = cfg(0.80, 0.70, 0.95, exact=0.5, false_over=0.0, over=0.95, empty=0, dups=0)
    assert ev.decide(metrics(v2), dumps(v2_latency=400), None, RULE, val_counts=VAL_OK)["decision"] == "REJECTED"


def test_pio_test_regression_rejects():
    v2 = cfg(0.80, 0.70, 0.95, exact=0.5, false_over=0.0, over=0.95, empty=0, dups=0)
    pio = {"models": {"pio_v1": {"f1": 0.86, "exact_count_1to6": 0.58}, "gel_v2": {"f1": 0.70, "exact_count_1to6": 0.50}}}
    assert ev.decide(metrics(v2), dumps(), pio, RULE, val_counts=VAL_OK)["decision"] == "REJECTED"


def test_failed_validation_acceptance_rejects_even_when_every_test_guard_holds():
    """Regression: the first evaluator version ignored this REJECTED clause. Numbers below are the real GEL V2 validation result (recall 0.661, exact 0.597)."""
    v2 = cfg(0.74, 0.62, 0.95, exact=0.40, false_over=0.03, over=0.92, empty=2, dups=1)
    real = {"precision": 0.9510, "recall": 0.6614, "f1": 0.7802, "exact_count_1to6": 0.5972, "negative_images_with_any_detection": "1/8"}
    out = ev.decide(metrics(v2), dumps(), None, RULE, val_counts=real)
    assert out["guards_held_count"] == "8/8" and out["decision"] == "REJECTED"
    assert out["rejection_reasons"] == ["full-training acceptance on val_selection"]
    failed = {k for k, c in out["val_acceptance"]["checks"].items() if not c["pass"]}
    assert failed == {"recall", "exact_count_1to6"}


def test_validation_acceptance_boundaries_are_inclusive():
    exactly = {"precision": 0.85, "recall": 0.70, "f1": 0.78, "exact_count_1to6": 0.60, "negative_images_with_any_detection": "4/8"}
    assert ev.val_acceptance(RULE, counts=exactly)["ok"] is True
    assert ev.val_acceptance(RULE, counts=exactly | {"negative_images_with_any_detection": "5/8"})["ok"] is False


class FakeBoxes:
    def __init__(self, xyxy, conf):
        import torch
        self.xyxy, self.conf = torch.tensor(xyxy, dtype=torch.float32).reshape(-1, 4), torch.tensor(conf, dtype=torch.float32)


class FakeModel:
    def __init__(self, boxes):
        self.boxes = boxes

    def predict(self, *a, **k):
        class R:  # noqa: D401
            pass
        r = R()
        r.boxes = self.boxes
        return [r]


def test_count_eval_counts_tp_fp_missed(tmp_path):
    import cv2
    (tmp_path / "images" / "val").mkdir(parents=True)
    (tmp_path / "labels" / "val").mkdir(parents=True)
    cv2.imwrite(str(tmp_path / "images" / "val" / "a.jpg"), np.zeros((100, 100, 3), np.uint8))
    (tmp_path / "labels" / "val" / "a.txt").write_text("0 0.25 0.25 0.2 0.2\n0 0.75 0.75 0.2 0.2\n")
    (tmp_path / "val.txt").write_text("./images/val/a.jpg\n")
    model = FakeModel(FakeBoxes([[15, 15, 35, 35], [0, 60, 10, 70]], [0.9, 0.8]))     # one correct box, one false positive; one chicken missed
    r = count_eval.count_eval(model, str(tmp_path), "val.txt")
    assert (r["tp"], r["fp"], r["missed"]) == (1, 1, 1)
    assert r["by_group"]["2"]["exact"] == 1.0            # predicted 2 boxes for 2 chickens: count right even though one box is wrong
