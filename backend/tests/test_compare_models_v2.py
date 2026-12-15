"""compare_models_v2: group bootstrap, per-count table, the pre-registered selection rule (never passes on missing evidence) and the test-split gate."""
import hashlib
import os
import subprocess
import sys

import numpy as np
import pytest
import yaml

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "scripts")
sys.path.insert(0, SCRIPTS)
import compare_models_v2 as cm  # noqa: E402

RULE = os.path.join(os.path.dirname(__file__), "..", "training", "pio_v2", "selection_rule.yaml")


def rec(group, n_gt, n_pred, conf=0.9, lat=100.0):
    gt = np.array([[10 + 30 * i, 10, 30 + 30 * i, 40] for i in range(n_gt)], float).reshape(-1, 4)
    pred = gt[:n_pred] if n_pred <= n_gt else np.vstack([gt, [[500 + 30 * i, 10, 520 + 30 * i, 40] for i in range(n_pred - n_gt)]])
    return {"group": group, "gt": gt, "pred": pred, "conf": [conf] * len(pred), "latency_ms": lat}


def test_group_bootstrap_resamples_groups_not_images():
    one_group = [("g", 1.0)] * 50
    ci = cm.group_bootstrap_ci(one_group)
    assert ci["n_groups"] == 1 and ci["n_images"] == 50 and ci["lo"] == ci["hi"] == 1.0
    mixed = [("a", 1.0)] * 10 + [("b", 0.0)] * 10
    ci = cm.group_bootstrap_ci(mixed, n_boot=500)
    assert ci["mean"] == 0.5 and ci["lo"] < 0.5 < ci["hi"] or ci["lo"] <= 0.5 <= ci["hi"]
    assert (ci["hi"] - ci["lo"]) > 0.5                                        # two groups -> very wide, as it should be
    assert cm.group_bootstrap_ci([])["mean"] is None


def test_count_table_covers_zero_to_over_limit():
    t = cm.count_table([(0, 0), (0, 1), (3, 3), (3, 2), (9, 8), (9, 9)])
    assert set(t) == {"0", "1", "2", "3", "4", "5", "6", ">6"}
    assert t["0"]["exact"] == 0.5 and t["3"]["exact"] == 0.5 and t[">6"]["images"] == 2 and t["1"]["images"] == 0 and t["1"]["exact"] is None


def test_summarise_slice_reports_empty_instead_of_pretending():
    assert cm.summarise_slice([], 0.25) == {"status": "EMPTY", "images": 0}


def test_summarise_slice_counts_negatives_and_zero_detections():
    s = cm.summarise_slice([rec("a", 0, 1), rec("b", 0, 0), rec("c", 4, 4), rec("d", 5, 0, conf=0.9)], 0.25)
    assert s["negative_images"] == 2 and s["negative_false_positive_rate"] == 0.5
    assert s["zero_detection_rate_on_positive_images"] == pytest.approx(0.5)
    assert s["exact_1_to_6"]["n_images"] == 2 and s["groups"] == 4


def slice_with(exact_56, exact_1, zero, neg_fp, over, lat=100.0, crops_exact=0.5, mae=1.0):
    return {"smartphone": {"exact_5_6": {"mean": exact_56}, "exact_1": {"mean": exact_1}, "exact_1_to_6": {"mean": 0.6},
                           "zero_detection_rate_on_positive_images": zero, "negative_false_positive_rate": neg_fp,
                           "over_limit": {"over_limit_detected": over}, "count_table": {">6": {"exact": 0.3}}, "latency_ms": {"median": lat}, "counting": {"mae": mae}},
            "pio_originals": {"over_limit": {"over_limit_detected": 1.0}},
            "pio_crops": {"counting": {"exact_count_accuracy": crops_exact}}}


def rule():
    return yaml.safe_load(open(RULE, encoding="utf-8"))


def test_selection_never_passes_on_missing_evidence():
    base = slice_with(0.3, 0.5, 0.1, 0.05, 0.4)
    res = cm.apply_selection_rule(rule(), base, slice_with(0.6, 0.7, 0.05, 0.05, 0.9))          # no onnx size / parity supplied
    assert res["eligibility"] == "UNDETERMINED"
    assert res["guards"]["onnx_file_size"]["verdict"] == "NOT_EVALUABLE"
    empty = cm.apply_selection_rule(rule(), {}, {})
    assert empty["eligibility"] == "UNDETERMINED" and all(v["verdict"] == "NOT_EVALUABLE" for k, v in empty["guards"].items() if k.startswith("smartphone"))


def test_selection_eligible_when_every_guard_holds():
    base = slice_with(0.3, 0.5, 0.10, 0.05, 0.4)
    res = cm.apply_selection_rule(rule(), base, slice_with(0.6, 0.7, 0.05, 0.05, 0.9), {"onnx_size_mb": 11.7, "parity_matched_fraction": 0.99})
    assert res["eligibility"] == "ELIGIBLE", res["guards"]


@pytest.mark.parametrize("cand,guard", [
    (slice_with(0.2, 0.7, 0.05, 0.05, 0.9), "smartphone_val_five_six_exact_count_not_worse"),           # regresses on the hardest groups
    (slice_with(0.6, 0.4, 0.05, 0.05, 0.9), "smartphone_val_one_chicken_exact_count_not_worse"),
    (slice_with(0.6, 0.7, 0.20, 0.05, 0.9), "smartphone_val_zero_detection_rate_not_worse"),
    (slice_with(0.6, 0.7, 0.05, 0.30, 0.9), "negative_false_positive_rate"),
    (slice_with(0.6, 0.7, 0.05, 0.05, 0.1), "over_limit_detection_on_smartphone_val_not_worse"),
    (slice_with(0.6, 0.7, 0.05, 0.05, 0.9, lat=300.0), "median_latency_ratio"),
])
def test_each_guard_can_veto_a_candidate(cand, guard):
    base = slice_with(0.3, 0.5, 0.10, 0.05, 0.4)
    res = cm.apply_selection_rule(rule(), base, cand, {"onnx_size_mb": 11.7, "parity_matched_fraction": 0.99})
    assert res["guards"][guard]["verdict"] == "FAIL" and res["eligibility"] == "INELIGIBLE"


def test_over_limit_on_pio_is_a_hard_guard():
    cand = slice_with(0.6, 0.7, 0.05, 0.05, 0.9)
    cand["pio_originals"]["over_limit"]["over_limit_detected"] = 0.5
    res = cm.apply_selection_rule(rule(), slice_with(0.3, 0.5, 0.1, 0.05, 0.4), cand, {"onnx_size_mb": 11.7, "parity_matched_fraction": 0.99})
    assert res["guards"]["over_limit_detection_on_pio_val_originals"]["verdict"] == "FAIL"


def test_test_split_is_gated_behind_the_frozen_rule_hash():
    base = [sys.executable, os.path.join(SCRIPTS, "compare_models_v2.py"), "--model", "existing=legacy", "--split", "test"]
    r = subprocess.run(base, capture_output=True, text=True)
    assert r.returncode != 0 and "Refusing the TEST split" in (r.stdout + r.stderr)
    sha = hashlib.sha256(open(RULE, "rb").read()).hexdigest()
    r2 = subprocess.run(base + ["--i-accept-final-test", "--expected-rule-sha256", "0" * 64], capture_output=True, text=True)
    assert r2.returncode != 0 and "Refusing the TEST split" in (r2.stdout + r2.stderr) and sha in (r2.stdout + r2.stderr)
