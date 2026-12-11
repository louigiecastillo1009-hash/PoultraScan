"""Scanner accuracy against actual scale weights (pure functions; nothing is estimated here).

Predictions are stored apart from actual measurements (regression value on the chicken row, AI
visual guess on the prediction row), so a user typing the real weight never overwrites what the
scanner predicted and the error can be evaluated honestly.
"""
from __future__ import annotations

import math

import numpy as np

from services.eval_metrics import absolute_percentage_error, regression_metrics

METHODS = ("ai_visual_weight_kg", "regression_weight_kg")


def _float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


def weight_errors(actual, regression_kg, ai_visual_kg) -> dict | None:
    """Percentage error of each ORIGINAL prediction against the actual scale weight (or None)."""
    actual = _float(actual)
    if actual is None:
        return None
    out = {}
    for name, value in (("regression", regression_kg), ("ai_visual", ai_visual_kg)):
        value = _float(value)
        if value is not None:
            out[name] = {"predicted_kg": round(value, 3),
                         "percentage_error": round(absolute_percentage_error(value, actual), 2)}
    return out or None


def evaluate(rows: list[dict]) -> dict:
    """Per-method MAE/RMSE/MAPE/R2/accuracy score, plus same-bird spread across camera distances."""
    out = {"methods": {}, "distance_consistency": {}}
    for method in METHODS:
        pairs = [(_float(r.get("actual_weight_kg")), _float(r.get(method))) for r in rows]
        pairs = [(a, p) for a, p in pairs if a is not None and p is not None]
        if pairs:
            actual, pred = zip(*pairs)
            m = regression_metrics(list(actual), list(pred))
            out["methods"][method] = {
                "n": m["n"], "mae_kg": m["mae"], "rmse_kg": m["rmse"], "mape_pct": m["mape_pct"],
                "r2": m["r2"], "scanner_accuracy_score_pct": m["scanner_accuracy_score_pct"],
            }
    for method in METHODS:
        by_bird: dict[str, list[tuple[float, float]]] = {}
        for r in rows:
            p, d = _float(r.get(method)), _float(r.get("camera_distance_cm"))
            if p is not None and d is not None:
                by_bird.setdefault(str(r.get("chicken_id") or ""), []).append((d, p))
        cvs = []
        for shots in by_bird.values():
            distances = [d for d, _ in shots]
            if len(shots) >= 2 and max(distances) - min(distances) >= 10:
                values = np.array([p for _, p in shots])
                cvs.append(float(values.std() / values.mean() * 100))
        if cvs:
            out["distance_consistency"][method] = {"birds": len(cvs), "mean_cv_pct": float(np.mean(cvs))}
    return out
