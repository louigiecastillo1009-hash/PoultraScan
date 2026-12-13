"""Offline training + validation helpers for the experimental fat / oil regressions.

Used by scripts/fit_fat_oil_models.py and scripts/benchmark_fat_oil_models.py and by tests. NOT imported on the
scan path: runtime inference is plain arithmetic in services/fat_oil_engine.py. Only numpy is required
(scikit-learn is used purely as an optional cross-check when it happens to be installed).

Only observed research measurements are used as training targets. Nothing is synthesised or interpolated.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os

import numpy as np

from services.eval_metrics import regression_metrics

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BACKEND, "datasets", "chicken_oil", "research")
DATASET_CSV = os.path.join(DATASET_DIR, "oil_yield_results.csv")
DATASET_META = os.path.join(DATASET_DIR, "dataset_metadata.json")
RESULTS_DIR = os.path.join(BACKEND, "datasets", "chicken_oil", "results")
FAT_ARTIFACT = os.path.join(BACKEND, "models", "fat", "experimental_fat_model.json")
OIL_ARTIFACT = os.path.join(BACKEND, "models", "oil", "experimental_oil_model.json")
RIDGE_ALPHA = 1.0   # fixed in advance (sklearn default); never searched


def sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load_metadata(path: str = DATASET_META) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_dataset(path: str = DATASET_CSV) -> dict:
    """Observed values as arrays + the researchers' recorded derived values (kept separate)."""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append(r)
    if not rows:
        raise ValueError("dataset is empty")
    ids = [r["chicken_id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate chicken_id: each experimental chicken may appear once")
    f = lambda k: np.array([float(r[k]) for r in rows])  # noqa: E731
    return {
        "ids": ids, "weight_kg": f("live_weight_kg"), "fat_g": f("collected_fat_g"), "oil_g": f("extracted_oil_g"),
        "recorded_yield_pct": f("recorded_individual_oil_yield_pct"), "recorded_volume_ml": f("recorded_oil_volume_ml"),
        "density": f("density_g_ml"),
    }


def yield_pct(oil_g, fat_g):
    return np.asarray(oil_g, float) / np.asarray(fat_g, float) * 100.0


def volume_ml(oil_g, density):
    return np.asarray(oil_g, float) / density


# ---- candidate lightweight models -------------------------------------------------------------------------
def fit_ols(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    xm, ym = x.mean(), y.mean()
    slope = float(((x - xm) * (y - ym)).sum() / ((x - xm) ** 2).sum())
    return {"kind": "ols", "slope": slope, "intercept": float(ym - slope * xm)}


def fit_ridge(x, y, alpha: float = RIDGE_ALPHA) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    xm, ym = x.mean(), y.mean()
    slope = float(((x - xm) * (y - ym)).sum() / (((x - xm) ** 2).sum() + alpha))
    return {"kind": "ridge", "slope": slope, "intercept": float(ym - slope * xm), "alpha": alpha}


def fit_origin(x, y) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    return {"kind": "through_origin", "slope": float((x * y).sum() / (x * x).sum()), "intercept": 0.0}


def fit_interp(x, y) -> dict:
    order = np.argsort(x)
    return {"kind": "interpolation", "x": [float(v) for v in np.asarray(x)[order]],
            "y": [float(v) for v in np.asarray(y)[order]]}


def predict(model: dict, x) -> np.ndarray:
    x = np.atleast_1d(np.asarray(x, float))
    if model["kind"] != "interpolation":
        return model["intercept"] + model["slope"] * x
    xs, ys = model["x"], model["y"]
    out = []
    for v in np.atleast_1d(x):
        # piecewise-linear between neighbours; beyond the ends, continue the nearest segment (extrapolation)
        i = int(np.clip(np.searchsorted(xs, v) - 1, 0, len(xs) - 2))
        s = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])
        out.append(ys[i] + s * (v - xs[i]))
    return np.array(out)


FITTERS = {"ols": fit_ols, "ridge": fit_ridge, "through_origin": fit_origin, "interpolation": fit_interp}


def leave_one_out(x, y, fitter=fit_ols) -> list[dict]:
    """Hold out each chicken once; the held-out chicken is never in its own training fold."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    folds = []
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        m = fitter(x[keep], y[keep])
        folds.append({"held_out_index": i, "train_indices": [int(j) for j in np.where(keep)[0]],
                      "x": float(x[i]), "actual": float(y[i]), "predicted": float(predict(m, x[i])[0]),
                      "extrapolated": bool(x[i] < x[keep].min() or x[i] > x[keep].max()),
                      "train_range": [float(x[keep].min()), float(x[keep].max())]})
    return folds


def summarize(folds: list[dict]) -> dict:
    actual, pred = [f["actual"] for f in folds], [f["predicted"] for f in folds]
    m = regression_metrics(actual, pred)
    errs = [abs(p - a) for a, p in zip(actual, pred)]
    pct = [e / abs(a) * 100 for e, a in zip(errs, actual)]
    return {"n": m["n"], "mae": m["mae"], "rmse": m["rmse"], "mape_pct": m["mape_pct"],
            "max_abs_error": max(errs), "max_pct_error": max(pct),
            "research_score_100_minus_mape": m["scanner_accuracy_score_pct"],
            "prediction_coverage": 1.0, "r2_leave_one_out": m["r2"]}


def sklearn_crosscheck(x, y) -> dict | None:
    """Optional independent check of the closed-form OLS. None when scikit-learn is not installed."""
    try:
        from sklearn.linear_model import LinearRegression
    except ImportError:
        return None
    lr = LinearRegression().fit(np.asarray(x, float).reshape(-1, 1), np.asarray(y, float))
    return {"slope": float(lr.coef_[0]), "intercept": float(lr.intercept_)}


def build_artifact(task: str, x, y, ids, meta: dict, csv_path: str, fitter=fit_ols) -> dict:
    """Runtime artifact: coefficients + metadata only. Validation is a SEPARATE report (see benchmark script)."""
    model = fitter(x, y)
    folds = leave_one_out(x, y, fitter)
    density = meta["research_density"]["value_g_per_ml"]
    target = {"fat": "collected_fat_g", "oil": "extracted_oil_g"}[task]
    return {
        "model_id": f"experimental-{task}-ols-5chickens",
        "task": f"estimate_{target}",
        "model_type": "ordinary_least_squares_linear_regression",
        "version": "0.1.0-experimental",
        "approval_status": "experimental",
        "training_dataset_id": meta["dataset_id"],
        "training_dataset_sha256": sha256(csv_path),
        "training_chicken_ids": list(ids),
        "sample_count": int(len(x)),
        "feature_names": ["live_weight_kg"], "feature_units": {"live_weight_kg": "kg"},
        "target_name": target, "target_units": "g",
        "equation": f"{target} = intercept + coefficient * live_weight_kg",
        "coefficients": {"live_weight_kg": model["slope"]}, "intercept": model["intercept"],
        "supported_input_range": {"live_weight_kg": [float(np.min(x)), float(np.max(x))]},
        "validation": {"method": "leave-one-chicken-out (LOOCV)", "metrics": summarize(folds),
                       "note": "5 records only: NOT independent production accuracy."},
        "research_density_g_per_ml": density if task == "oil" else None,
        "density_note": meta["research_density"]["kind"] if task == "oil" else None,
        "trained_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds"),
        "known_limitations": [
            "Trained on five experimental chickens; unfamiliar breeds, ages, sexes, diets or extraction methods are untested.",
            "Target is the researchers' collected fat, not total body fat. The camera cannot observe internal fat.",
            "Live weight may itself be a smartphone estimate; its error propagates (slope x weight error).",
            "Leave-one-out folds at the weight extremes extrapolate beyond their training range.",
        ],
    }


def is_finite_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
