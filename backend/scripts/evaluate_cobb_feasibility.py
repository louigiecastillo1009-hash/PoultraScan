"""Grouped cross-validation of PIXEL features against the (inferred) weights of the Cobb photos.

Purpose: measure whether detector-box pixel features carry weight information WITHOUT a physical scale.
This is a feasibility check, not a production model; nothing here writes weight_model.json.

Groups are weighing bundles (one folder = one weighing); photos of a bundle never straddle train/test.
Reports MAE (g), MAPE, RMSE (g), R^2 and 100-MAPE for: predict-the-mean baseline, pixel-box models.

Usage (from backend/): python scripts/evaluate_cobb_feasibility.py [research_local/cobb_detections.csv]
"""
from __future__ import annotations

import csv
import sys

import numpy as np


def metrics(y, p) -> dict:
    err = p - y
    return {"MAE_g": float(np.mean(np.abs(err))), "MAPE_%": float(np.mean(np.abs(err) / y) * 100),
            "RMSE_g": float(np.sqrt(np.mean(err ** 2))),
            "R2": float(1 - np.sum(err ** 2) / np.sum((y - y.mean()) ** 2))}


def grouped_folds(groups: np.ndarray, k: int, seed: int = 0):
    uniq = np.unique(groups)
    rng = np.random.default_rng(seed)
    rng.shuffle(uniq)
    for i in range(k):
        test_groups = set(uniq[i::k])
        mask = np.array([g in test_groups for g in groups])
        yield ~mask, mask


def cv_predict(X, y, groups, k=5, degree=1):
    pred = np.full(len(y), np.nan)
    for train, test in grouped_folds(groups, k):
        A = np.column_stack([np.ones(train.sum())] + [X[train] ** d for d in range(1, degree + 1)])
        beta, *_ = np.linalg.lstsq(A, y[train], rcond=None)
        B = np.column_stack([np.ones(test.sum())] + [X[test] ** d for d in range(1, degree + 1)])
        pred[test] = B @ beta
    return pred


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "research_local/cobb_detections.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    total = len(rows)
    hit = [r for r in rows if r["n_boxes"] != "0" and r["box_w_px"]]
    print(f"photos={total} bundles={len({r['bundle'] for r in rows})} photos with a chicken box={len(hit)} ({100*len(hit)/total:.0f}%)")
    print(f"multiple boxes in {sum(int(r['n_boxes'])>1 for r in rows)} photos; box touches image edge in "
          f"{sum(r['touches_edge']=='1' for r in hit)} of {len(hit)}")
    y = np.array([float(r["weight_g_inferred"]) for r in hit])
    groups = np.array([r["bundle"] for r in hit])
    long_side = np.array([max(float(r["box_w_px"]), float(r["box_h_px"])) for r in hit])
    area = np.array([float(r["box_area_frac"]) for r in hit])
    img_long = np.array([max(float(r["img_w"]), float(r["img_h"])) for r in hit])
    print(f"weighed bundles with a usable photo={len(set(groups))}, photo weight range {y.min():.0f}-{y.max():.0f} g")
    print("\nGrouped 5-fold CV (test bundles never seen in training):")
    print(f"{'model':46s}{'MAE g':>9}{'MAPE %':>9}{'RMSE g':>9}{'R2':>8}")
    base = np.empty(len(y))
    for train, test in grouped_folds(groups, 5):
        base[test] = y[train].mean()
    candidates = {
        "baseline: predict the training mean": base,
        "box long side (px)": cv_predict(long_side, y, groups),
        "sqrt(box area fraction)": cv_predict(np.sqrt(area), y, groups),
        "box long side / image long side": cv_predict(long_side / img_long, y, groups),
        "same, quadratic": cv_predict(long_side / img_long, y, groups, degree=2),
    }
    for name, pred in candidates.items():
        m = metrics(y, pred)
        print(f"{name:46s}{m['MAE_g']:9.0f}{m['MAPE_%']:9.1f}{m['RMSE_g']:9.0f}{m['R2']:8.2f}")
    # What camera distance does to the same bird: spread of the size feature inside one bundle.
    spreads = []
    for g in np.unique(groups):
        v = (long_side / img_long)[groups == g]
        if len(v) > 2:
            spreads.append(v.std() / v.mean())
    print(f"\nwithin-bundle coefficient of variation of the size feature (same bird, different shots): "
          f"median {np.median(spreads):.2f} over {len(spreads)} bundles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
