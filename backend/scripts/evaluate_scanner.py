"""Compare scanner weight estimates with actual scale weights, using REAL measurements only.

Input CSV (the file from GET /api/research/measurements.csv, after actual_weight_kg is filled in):
    required: chicken_id, actual_weight_kg
    methods (each optional, evaluated if present): ai_visual_weight_kg, regression_weight_kg
    optional: camera_distance_cm  (enables the camera-distance consistency check)

Reports, per method: n, MAE (kg), RMSE (kg), MAPE (%), R2, and the research-defined
Scanner Accuracy Score (%) = 100 - MAPE. That score is NOT classification accuracy or confidence.
Rows without a value for a method are excluded from that method, so methods are compared on
possibly different row sets: n is printed for each.

Usage:  python scripts/evaluate_scanner.py measurements.csv

Nothing is estimated or simulated here. With no usable rows the script says so and exits non-zero.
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
from services.eval_metrics import regression_metrics  # noqa: E402

METHODS = ("ai_visual_weight_kg", "regression_weight_kg")


def _float(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


def evaluate(rows: list[dict]) -> dict:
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
    # Same bird photographed at different distances: how much do the estimates differ?
    for method in METHODS:
        by_bird: dict[str, list[tuple[float, float]]] = {}
        for r in rows:
            p, d = _float(r.get(method)), _float(r.get("camera_distance_cm"))
            if p is not None and d is not None:
                by_bird.setdefault(r.get("chicken_id") or "", []).append((d, p))
        cvs = []
        for shots in by_bird.values():
            distances = [d for d, _ in shots]
            if len(shots) >= 2 and max(distances) - min(distances) >= 10:
                values = np.array([p for _, p in shots])
                cvs.append(float(values.std() / values.mean() * 100))
        if cvs:
            out["distance_consistency"][method] = {"birds": len(cvs), "mean_cv_pct": float(np.mean(cvs))}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    args = ap.parse_args(argv)
    with open(args.csv, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    result = evaluate(rows)
    if not result["methods"]:
        print("No rows with both an actual_weight_kg and an estimate: nothing to evaluate.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
