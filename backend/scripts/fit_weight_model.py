"""Fit and evaluate the calibrated weight model from REAL labeled data.

Input CSV (one row per photo; a chicken may have several photos at different distances):
    required: chicken_id, actual_weight_kg, body_length_cm, body_width_cm
    optional: camera_distance_cm, calibration_method, detected_chicken_id
The file exported by GET /api/research/measurements.csv works as-is once actual_weight_kg
has been filled in from a weighing scale. Lengths/widths come from photos that include the
calibration marker (rows whose calibration_method is "none" are skipped).

Rows are validated before fitting: positive numbers, plausible units (a weight above 15 kg or a
length outside 5-120 cm is rejected as a probable unit mistake), and duplicate rows dropped.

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
import datetime
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


MAX_WEIGHT_KG, LENGTH_RANGE_CM, WIDTH_RANGE_CM = 15.0, (5.0, 120.0), (3.0, 80.0)


def load_with_report(path):
    """Validated rows plus a report of what was dropped and why (nothing is silently ignored)."""
    ids, y, length, width, dist = [], [], [], [], []
    report = {"rows": 0, "kept": 0, "skipped": {}}
    seen = set()

    def skip(reason):
        report["skipped"][reason] = report["skipped"].get(reason, 0) + 1

    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            report["rows"] += 1
            if (row.get("calibration_method") or "marker").strip().lower() == "none":
                skip("no calibration marker"); continue
            try:
                w, ln, wd = (float(row["actual_weight_kg"]), float(row["body_length_cm"]), float(row["body_width_cm"]))
            except (KeyError, ValueError, TypeError):
                skip("missing or non-numeric weight/length/width"); continue
            if not all(math.isfinite(v) and v > 0 for v in (w, ln, wd)):
                skip("non-positive value"); continue
            if w > MAX_WEIGHT_KG:
                skip(f"weight above {MAX_WEIGHT_KG:g} kg (grams entered as kg?)"); continue
            if not LENGTH_RANGE_CM[0] <= ln <= LENGTH_RANGE_CM[1] or not WIDTH_RANGE_CM[0] <= wd <= WIDTH_RANGE_CM[1]:
                skip("length/width outside plausible cm range (mm or px entered?)"); continue
            key = (row.get("detected_chicken_id") or "", row["chicken_id"], round(w, 3), round(ln, 2), round(wd, 2))
            if key in seen:
                skip("duplicate row"); continue
            seen.add(key)
            ids.append(row["chicken_id"]); y.append(w); length.append(ln); width.append(wd)
            try:
                dist.append(float(row.get("camera_distance_cm") or "nan"))
            except ValueError:
                dist.append(float("nan"))
    report["kept"] = len(y)
    return (np.array(ids), np.array(y), np.array(length), np.array(width)), np.array(dist), report


def load(path):
    return load_with_report(path)[0]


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
    return {"mae_kg": m["mae"], "mape_pct": m["mape_pct"], "rmse_kg": m["rmse"], "r2": m["r2"],
            "scanner_accuracy_score_pct": m["scanner_accuracy_score_pct"], "n_photos": m["n"]}


def distance_consistency(ids, pred, dist):
    """Spread of predictions for the SAME bird photographed at different distances (held-out predictions).

    Returns the mean coefficient of variation (%) over birds with 2+ photos taken at distances that
    differ by at least 10 cm, or None when the data has no such birds. Lower is better.
    """
    cvs = []
    for bird in np.unique(ids):
        mask = (ids == bird) & ~np.isnan(dist)
        if mask.sum() >= 2 and np.ptp(dist[mask]) >= 10:
            p = pred[mask]
            cvs.append(float(np.std(p) / np.mean(p) * 100))
    return {"birds": len(cvs), "mean_cv_pct": float(np.mean(cvs))} if cvs else None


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
    ap.add_argument("--out", default=None,
                    help="default: models/candidates/weight_model_<version>.json (approve it with scripts/model_registry.py)")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--min-chickens", type=int, default=20)
    ap.add_argument("--dataset-version", default=None)
    ap.add_argument("--source", default=None, help="where the data came from (citation/DOI/licence), recorded in the artifact")
    ap.add_argument("--limitation", action="append", default=[],
                    help="known limitation to record in the artifact (repeatable)")
    ap.add_argument("--measurement-method", default=None,
                    help="how length/width were obtained, e.g. 'tape measure' (default: marker-calibrated photo)")
    args = ap.parse_args(argv)

    (ids, y, length, width), dist, report = load_with_report(args.csv)
    print("Rows read: %d, kept: %d, skipped: %s" % (report["rows"], report["kept"], report["skipped"] or "none"))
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
        "regression_type": "multiple linear regression on log-transformed features",
        "equation": "ln(weight_kg) = intercept + coef_log_length*ln(length_cm) + coef_log_width*ln(width_cm)",
        "feature_names": ["body_length_cm", "body_width_cm"],
        "feature_units": {"body_length_cm": "cm", "body_width_cm": "cm", "output": "kg"},
        "intercept": float(coef[0]), "coef_log_length": float(coef[1]), "coef_log_width": float(coef[2]),
        "valid_range": {"length_cm": [float(length.min()), float(length.max())],
                        "width_cm": [float(width.min()), float(width.max())]},
        "calibration_requirements": "Lengths and widths must be measured in cm from a photo containing the "
                                    "known-size calibration marker; raw pixel sizes must never be used.",
        "dataset_version": args.dataset_version or datetime.date.today().isoformat(),
        "trained_at": datetime.date.today().isoformat(),
        "trained_on": {"chickens": int(n_chickens), "photos": int(len(y))},
        "dataset_source": args.source,
        "measurement_method": args.measurement_method or "marker-calibrated photo",
        "known_limitations": args.limitation,
        "metrics": {"grouped_cv": cv, "distance_consistency": distance_consistency(ids, cv_pred, dist)},
        "actual_vs_predicted_cv": [
            {"chicken_id": str(i), "actual_kg": float(a), "predicted_kg": float(p)}
            for i, a, p in zip(ids, y, cv_pred)
        ],
    }
    from scan_cv.weight_model import model_problems
    problems = model_problems(model)
    print(json.dumps(model["metrics"], indent=2))
    if problems:
        print("NOT activated - the artifact would be rejected at load time: " + "; ".join(problems), file=sys.stderr)
        return 3
    out = args.out or os.path.join(os.path.dirname(__file__), "..", "models", "candidates",
                                   f"weight_model_{model['version']}_{model['dataset_version']}.json")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(model, fh, indent=2)
    args.out = out
    print(f"Wrote {os.path.abspath(args.out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
