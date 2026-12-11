"""Evaluation metrics (pure functions). Used by the fitting/evaluation scripts
and tests; nothing here fabricates results - empty inputs raise."""
from __future__ import annotations

import math


def _pairs(actual, predicted):
    if len(actual) != len(predicted) or not actual:
        raise ValueError("actual and predicted must be non-empty and equal length")
    return list(zip(map(float, actual), map(float, predicted)))


def absolute_percentage_error(predicted: float, actual: float) -> float:
    """|Predicted - Actual| / Actual x 100"""
    if actual == 0:
        raise ValueError("Actual value must be non-zero for percentage error")
    return abs(predicted - actual) / abs(actual) * 100.0


def scanner_accuracy_score(mape_pct: float) -> float:
    """Research-defined Scanner Accuracy Score (%) = 100 - MAPE.

    This is NOT classification accuracy and NOT a model confidence. It is only meaningful for
    independently weighed birds, and it can be negative when the error exceeds 100%.
    """
    return 100.0 - float(mape_pct)


def regression_metrics(actual, predicted) -> dict:
    pairs = _pairs(actual, predicted)
    n = len(pairs)
    errs = [p - a for a, p in pairs]
    mean_a = sum(a for a, _ in pairs) / n
    ss_tot = sum((a - mean_a) ** 2 for a, _ in pairs)
    ss_res = sum(e * e for e in errs)
    return {
        "n": n,
        "mae": sum(abs(e) for e in errs) / n,
        "mape_pct": sum(absolute_percentage_error(p, a) for a, p in pairs) / n,
        "scanner_accuracy_score_pct": scanner_accuracy_score(sum(absolute_percentage_error(p, a) for a, p in pairs) / n),
        "rmse": math.sqrt(ss_res / n),
        "r2": (1 - ss_res / ss_tot) if ss_tot > 0 else None,  # undefined for constant actuals
    }


def classification_metrics(expert, system, positive="ABNORMAL", inconclusive="INCONCLUSIVE") -> dict:
    """Compare system labels with expert labels.

    Inconclusive system outputs are counted separately (inconclusive rate) and
    excluded from the confusion matrix, so abstaining is never scored as correct.
    """
    if len(expert) != len(system) or not expert:
        raise ValueError("expert and system must be non-empty and equal length")
    pairs = list(zip(expert, system))
    tp = fp = tn = fn = inc = 0
    for e, s in zip(expert, system):
        if s == inconclusive:
            inc += 1
            continue
        if s == positive and e == positive:
            tp += 1
        elif s == positive:
            fp += 1
        elif e == positive:
            fn += 1
        else:
            tn += 1
    decided = tp + fp + tn + fn

    def div(a, b):
        return a / b if b else None

    precision, recall = div(tp, tp + fp), div(tp, tp + fn)
    return {
        "n": len(pairs), "decided": decided, "inconclusive": inc,
        "inconclusive_rate": inc / len(pairs),
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "accuracy": div(tp + tn, decided), "precision": precision, "recall": recall,
        "specificity": div(tn, tn + fp),
        "f1": div(2 * precision * recall, precision + recall) if precision is not None and recall is not None and (precision + recall) else None,
    }
