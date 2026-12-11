"""Fit and evaluate the calibrated weight model from REAL labeled data.

Input CSV columns (one row per photo; a chicken may have several photos at
different distances/angles):
    chicken_id, actual_weight_kg, body_length_cm, body_width_cm
Take lengths/widths from /api/scan/validate output (features.body_length_cm,
features.body_width_cm) on photos that include the calibration marker, and
actual_weight_kg from a weighing scale.

Usage:
    python scripts/fit_weight_model.py data.csv [--out models/weight_model.json]
                                                [--folds 5] [--min-chickens 20]

Evaluation is grouped K-fold BY chicken_id, so photos of the same bird never
sit in both train and test (no leakage). Nothing is written if there is too
little data; no coefficients are ever invented.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def load(path):
    ids, y, length, width = [], [], [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            try:
                vals = (float(row["actual_weight_kg"]), float(row["body_length_cm"]), float(row["body_width_cm"]))
            except (KeyError, ValueError):
                continue
            if min(vals) <= 0:
                continue
            ids.append(row["chicken_id"])
            y.append(vals[0]); length.append(vals[1]); width.append(vals[2])
    return np.array(ids), np.array(y), np.array(length), np.array(width)


def design(length, width):
    return np.column_stack([np.ones_like(length), np.log(length), np.log(width)])


def fit(length, width, y):
    coef, *_ = np.linalg.lstsq(design(length, width), np.log(y), rcond=None)
    return coef


def predict(coef, length, width):
    return np.exp(design(length, width) @ coef)


def metrics(actual, pred):
    from services.eval_metrics import regression_metrics
    m = regression_metrics(list(actual), list(pred))
    return {"mae_kg": m["mae"], "mape_pct": m["mape_pct"], "rmse_kg": m["rmse"], "r2": m["r2"], "n_photos": m["n"]}


def grouped_cv(ids, y, length, width, folds, seed=0):
    uniq = np.unique(ids)
    rng = np.random.default_rng(seed)
    rng.shuffle(uniq)
    parts = np.array_split(uniq, min(folds, len(uniq)))
    preds = np.full_like(y, np.nan, dtype=float)
    for held in parts:
        test = np.isin(ids, held)
        coef = fit(length[~test], width[~test], y[~test])
        preds[test] = predict(coef, length[test], width[test])
    return preds


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "models", "weight_model.json"))
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--min-chickens", type=int, default=20)
    args = ap.parse_args(argv)

    ids, y, length, width = load(args.csv)
    n_chickens = len(np.unique(ids))
    if n_chickens < args.min_chickens:
        print(f"Refusing to fit: {n_chickens} distinct chickens < required {args.min_chickens}. "
              "Collect more scale-weighed birds first.", file=sys.stderr)
        return 2

    cv_pred = grouped_cv(ids, y, length, width, args.folds)
    cv = metrics(y, cv_pred)
    coef = fit(length, width, y)
    model = {
        "version": f"loglinear-{n_chickens}birds",
        "experimental": True,
        "intercept": float(coef[0]), "coef_log_length": float(coef[1]), "coef_log_width": float(coef[2]),
        "valid_range": {"length_cm": [float(length.min()), float(length.max())]},
        "trained_on": {"chickens": int(n_chickens), "photos": int(len(y))},
        "metrics": {"grouped_cv": cv},
        "actual_vs_predicted_cv": [
            {"chicken_id": str(i), "actual_kg": float(a), "predicted_kg": float(p)}
            for i, a, p in zip(ids, y, cv_pred)
        ],
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(model, fh, indent=2)
    print(json.dumps(model["metrics"], indent=2))
    print(f"Wrote {os.path.abspath(args.out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
