"""Fit extracted-oil regression from REAL extraction data.

CSV columns (one row per measurement): chicken_id, live_weight_kg (or actual_weight_kg), initial_fat_g,
extracted_oil_g. The file from GET /api/research/measurements.csv works once extractions are filled in.
Total live weight is NOT fat weight: initial_fat_g is the weighed fat removed from the bird.
Fits  oil_g = intercept + slope * live_weight_kg  (linear baseline) and reports
grouped K-fold metrics (MAE, MAPE, RMSE, R2), split BY chicken so one bird never
sits in both train and test. Also reports the mean measured oil yield (oil/fat x 100).
Refuses to fit below --min-chickens; writes models/oil_model.json only when it fits.
No coefficients are ever invented.

Usage: python scripts/fit_oil_model.py data.csv [--out models/oil_model.json] [--folds 5] [--min-chickens 20]
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services.eval_metrics import regression_metrics  # noqa: E402
from services.oil_estimator import OilMeasurementError, oil_yield_percent  # noqa: E402


def load(path):
    ids, w, fat, oil = [], [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                weight = float(row.get("live_weight_kg") or row["actual_weight_kg"])
                f, o = float(row["initial_fat_g"]), float(row["extracted_oil_g"])
                oil_yield_percent(o, f)  # rejects physically impossible rows
            except (KeyError, ValueError, OilMeasurementError):
                continue
            if weight <= 0:
                continue
            ids.append(row["chicken_id"]); w.append(weight); fat.append(f); oil.append(o)
    return np.array(ids), np.array(w), np.array(fat), np.array(oil)


def fit(w, oil):
    slope, intercept = np.polyfit(w, oil, 1)
    return float(slope), float(intercept)


def grouped_cv(ids, w, oil, folds, seed=0):
    uniq = np.unique(ids)
    np.random.default_rng(seed).shuffle(uniq)
    preds = np.full_like(oil, np.nan, dtype=float)
    for held in np.array_split(uniq, min(folds, len(uniq))):
        test = np.isin(ids, held)
        slope, intercept = fit(w[~test], oil[~test])
        preds[test] = intercept + slope * w[test]
    return preds


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", default=None,
                    help="default: models/candidates/oil_model_<version>.json (approve it with scripts/model_registry.py)")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--min-chickens", type=int, default=20)
    ap.add_argument("--dataset-version", default=None)
    args = ap.parse_args(argv)
    ids, w, fat, oil = load(args.csv)
    n = len(np.unique(ids))
    if n < args.min_chickens:
        print(f"Refusing to fit: {n} chickens < required {args.min_chickens}.", file=sys.stderr)
        return 2
    cv = regression_metrics(list(oil), list(grouped_cv(ids, w, oil, args.folds)))
    slope, intercept = fit(w, oil)
    model = {
        "version": f"linear-oil-{n}birds", "experimental": True,
        "regression_type": "simple linear regression",
        "equation": "extracted_oil_g = intercept_g + slope_g_per_kg * live_weight_kg",
        "feature_names": ["live_weight_kg"], "feature_units": {"live_weight_kg": "kg", "output": "g"},
        "dataset_version": args.dataset_version or datetime.date.today().isoformat(),
        "trained_at": datetime.date.today().isoformat(),
        "slope_g_per_kg": slope, "intercept_g": intercept,
        "valid_range": {"weight_kg": [float(w.min()), float(w.max())]},
        "trained_on": {"chickens": int(n), "rows": int(len(w))},
        "metrics": {"grouped_cv": cv,
                    "mean_measured_oil_yield_pct": float(np.mean([oil_yield_percent(o, f) for o, f in zip(oil, fat)]))},
    }
    from services.oil_estimator import model_problems
    problems = model_problems(model)
    print(json.dumps(model["metrics"], indent=2))
    if problems:
        print("NOT activated - the artifact would be rejected at load time: " + "; ".join(problems), file=sys.stderr)
        return 3
    out = args.out or os.path.join(os.path.dirname(__file__), "..", "models", "candidates",
                                   f"oil_model_{model['version']}_{model['dataset_version']}.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(model, fh, indent=2)
    args.out = out
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
