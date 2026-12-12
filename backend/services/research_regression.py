"""Small-sample regression experiments (numpy only, offline; nothing here runs inside a scan request).

Design rules for ~10 birds:
* Leave-one-group-out validation (group = chicken). Every learned step (feature standardisation, ridge strength) is
  fitted on the training fold only; the held-out label is never seen by it.
* The candidate feature sets are listed up-front by the caller, not searched, and ALL results are reported.
* Predictors are log-transformed sizes (allometric form ln W = a + b ln size); inputs must be positive and finite,
  otherwise the sample is counted as unsupported, never imputed with zero.
* Mean/median-of-training-fold baselines are included, so a model must beat "guess the average".
"""
from __future__ import annotations

import math

import numpy as np

from services.eval_metrics import absolute_percentage_error, regression_metrics

FORBIDDEN_FEATURE_WORDS = ("weight", "kg", "price", "label", "actual", "filename", "scale_reading", "total", "unit")


def assert_no_leakage(feature_names: list[str]) -> None:
    """Refuse feature names that look like targets or scale evidence."""
    bad = [n for n in feature_names if any(w in n.lower() for w in FORBIDDEN_FEATURE_WORDS)]
    if bad:
        raise ValueError(f"possible target leakage in features: {bad}")


def _design(X: np.ndarray, mean=None, std=None):
    if mean is None:
        mean, std = X.mean(0), X.std(0)
        std = np.where(std < 1e-12, 1.0, std)
    return (X - mean) / std, mean, std


def _fit_ridge(Z: np.ndarray, y: np.ndarray, alpha: float):
    A = np.hstack([np.ones((len(Z), 1)), Z])
    reg = alpha * np.eye(A.shape[1])
    reg[0, 0] = 0.0                                   # the intercept is not penalised
    return np.linalg.solve(A.T @ A + reg, A.T @ y)


def _predict(coef, Z):
    return coef[0] + Z @ coef[1:]


def _inner_alpha(Z, y, grid):
    """Pick ridge strength by leave-one-out INSIDE the training fold only."""
    if len(y) < 4:
        return grid[len(grid) // 2]
    best, best_err = grid[0], math.inf
    for a in grid:
        err = 0.0
        for i in range(len(y)):
            keep = np.arange(len(y)) != i
            zt, m, s = _design(Z[keep])
            err += float((_predict(_fit_ridge(zt, y[keep], a), (Z[i:i + 1] - m) / s)[0] - y[i]) ** 2)
        if err < best_err:
            best, best_err = a, err
    return best


def loo_evaluate(rows: list[dict], feature_names: list[str], model: str, groups: list | None = None,
                 alphas=(0.1, 1.0, 10.0)) -> dict:
    """rows: [{"id", "actual_kg", <feature>: value}, ...]. model: mean | median | linear | ridge."""
    if feature_names:
        assert_no_leakage(feature_names)
    usable, unsupported = [], []
    for i, r in enumerate(rows):
        vals = [r.get(f) for f in feature_names]
        ok = r.get("actual_kg") and r["actual_kg"] > 0 and all(
            isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in vals)
        (usable if ok else unsupported).append(i)
    n = len(usable)
    preds = {}
    if n >= 3:
        y = np.log(np.array([rows[i]["actual_kg"] for i in usable]))
        X = np.log(np.array([[rows[i][f] for f in feature_names] for i in usable])) if feature_names else np.zeros((n, 0))
        g = [(groups[i] if groups else rows[i]["id"]) for i in usable]
        for held in sorted(set(g)):
            test = np.array([x == held for x in g])
            train = ~test
            if train.sum() < 2:
                continue
            if model in ("mean", "median"):
                pred_log = np.full(int(test.sum()), (np.mean if model == "mean" else np.median)(y[train]))
            else:
                Zt, mean, std = _design(X[train])
                a = _inner_alpha(X[train], y[train], alphas) if model == "ridge" else 0.0
                coef = _fit_ridge(Zt, y[train], a)
                pred_log = _predict(coef, (X[test] - mean) / std)
            for idx, p in zip(np.nonzero(test)[0], pred_log):
                preds[rows[usable[idx]]["id"]] = float(math.exp(p))
    covered = [rows[i] for i in usable if rows[i]["id"] in preds]
    out = {"model": model, "features": list(feature_names), "n_total": len(rows), "n_unsupported": len(unsupported),
           "n_predicted": len(covered), "coverage": (len(covered) / len(rows)) if rows else 0.0,
           "predictions": {r["id"]: round(preds[r["id"]], 4) for r in covered}}
    if len(covered) >= 2:
        actual = [r["actual_kg"] for r in covered]
        predicted = [preds[r["id"]] for r in covered]
        m = regression_metrics(actual, predicted)
        pct = [absolute_percentage_error(p, a) for a, p in zip(actual, predicted)]
        signed = [p - a for a, p in zip(actual, predicted)]
        out.update(metrics=m, median_ape_pct=float(np.median(pct)), max_ape_pct=max(pct),
                   bias_kg=sum(signed) / len(signed), overestimates=sum(s > 0 for s in signed),
                   underestimates=sum(s < 0 for s in signed))
    else:
        out["metrics"] = None
    return out
