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
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.accuracy import evaluate  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--compare-methods", action="store_true",
                    help="A (box only) vs B (outline features) vs C (two photos) on the same birds")
    args = ap.parse_args(argv)
    with open(args.csv, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if args.compare_methods:
        from services.accuracy import compare_methods
        comparison = compare_methods(rows)
        if not comparison["groups"]:
            print("No rows with scan_method, actual_weight_kg and ai_visual_weight_kg: nothing to compare.", file=sys.stderr)
            return 2
        print(json.dumps(comparison, indent=2))
        return 0
    result = evaluate(rows)
    if not result["methods"]:
        print("No rows with both an actual_weight_kg and an estimate: nothing to evaluate.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
