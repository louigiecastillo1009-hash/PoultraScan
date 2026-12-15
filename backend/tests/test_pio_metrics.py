"""Metric code used to compare detectors. Hand-computable synthetic cases: these prove the arithmetic, not any model."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pio_metrics as pm  # noqa: E402


def box(x, y, s=10):
    return [x, y, x + s, y + s]


def image(pred, conf, gt):
    return {"pred": np.array(pred, float).reshape(-1, 4), "conf": np.array(conf, float), "gt": np.array(gt, float).reshape(-1, 4)}


def test_iou_matrix_basic():
    m = pm.iou_matrix(np.array([box(0, 0)], float), np.array([box(0, 0), box(5, 0), box(50, 50)], float))
    assert m[0, 0] == 1.0 and abs(m[0, 1] - (50 / 150)) < 1e-9 and m[0, 2] == 0.0


def test_perfect_detector_scores_one():
    gt = [box(0, 0), box(30, 0), box(60, 0)]
    r = pm.detection_metrics([image(gt, [0.9, 0.8, 0.7], gt)], 0.5)
    assert r["precision"] == 1 and r["recall"] == 1 and r["f1"] == 1 and r["mAP50"] == 1.0 and r["mAP50_95"] == 1.0


def test_missed_false_positive_and_duplicate_are_separated():
    gt = [box(0, 0), box(30, 0)]
    pred = [box(0, 0), box(1, 0), box(200, 200)]                  # a hit, the same bird again, a stray box; the 2nd bird is missed
    r = pm.detection_metrics([image(pred, [0.9, 0.8, 0.7], gt)], 0.5)
    assert (r["true_positives"], r["duplicate_detections"], r["false_positives"], r["missed_chickens"]) == (1, 1, 1, 1)
    assert r["precision"] == pytest.approx(1 / 3) and r["recall"] == pytest.approx(0.5)


def test_operating_threshold_filters_low_confidence_but_map_uses_all():
    gt = [box(0, 0)]
    r = pm.detection_metrics([image([box(0, 0)], [0.3], gt)], 0.5)
    assert r["predictions"] == 0 and r["recall"] == 0 and r["missed_chickens"] == 1
    assert r["mAP50"] > 0.9                                        # the box exists at low confidence: the curve still sees it


def test_average_precision_known_value():
    # 2 GT; ranking TP, FP, TP -> precision at recall .5 is 1.0 and at recall 1.0 is 2/3
    ap = pm.average_precision(np.array([True, False, True]), 2)
    assert ap == pytest.approx((51 * 1.0 + 50 * (2 / 3)) / 101, abs=1e-6)


def test_counting_metrics():
    pairs = [(1, 1), (2, 3), (3, 2), (6, 6), (8, 7)]
    c = pm.counting_metrics(pairs)
    assert c["exact_count_accuracy"] == pytest.approx(2 / 5) and c["mae"] == pytest.approx(0.6) and c["bias"] == pytest.approx(-0.2)
    by = pm.counting_by_actual(pairs)
    assert by["1"]["exact_count_accuracy"] == 1 and by["2"]["overcounted_images"] == 1 and by[">6"]["images"] == 1 and by["4"] == {"images": 0}


def test_over_limit_detection_is_judged_on_counts_not_truncated():
    pairs = [(7, 7), (8, 6), (9, 12), (3, 3), (6, 7)]               # one false alarm at 6, one over-limit scene missed (8 -> 6)
    o = pm.over_limit_detection(pairs, 6)
    assert o["over_limit_detected"] == pytest.approx(2 / 3) and o["false_over_limit_alarms"] == pytest.approx(1 / 2)
