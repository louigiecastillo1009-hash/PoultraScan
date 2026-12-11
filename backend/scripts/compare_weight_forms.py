"""Compare regression forms on a Research CSV with repeated K-fold CV (one row = one independent bird).

Evaluation only: writes nothing. Reports held-out MAE, MAPE, RMSE, R^2 and 100-MAPE.
Forms: predict-the-mean baseline; the production form ln(W)=a+b ln(L)+c ln(Wd); simpler/richer forms to
show whether the production form is adequate and which measurements carry weight information.
Features marked (*) are NOT produced by the scanner and are listed only to show what the data supports.

Usage (from backend/): python scripts/compare_weight_forms.py research_local/zenodo_14994015/awka_research.csv
"""
from __future__ import annotations

import csv
import sys

import numpy as np


def metrics(y, p):
    err = p - y
    mape = float(np.mean(np.abs(err) / y) * 100)
    return {"MAE_kg": float(np.mean(np.abs(err))), "MAPE_%": mape, "RMSE_kg": float(np.sqrt(np.mean(err ** 2))),
            "R2": float(1 - np.sum(err ** 2) / np.sum((y - y.mean()) ** 2)), "100-MAPE": 100 - mape}


def cv(X, y, log_target=True, k=5, repeats=20):
    out = []
    for seed in range(repeats):
        idx = np.random.default_rng(seed).permutation(len(y))
        pred = np.empty(len(y))
        for part in np.array_split(idx, k):
            train = np.setdiff1d(idx, part)
            A = np.column_stack([np.ones(len(train)), X[train]])
            t = np.log(y[train]) if log_target else y[train]
            beta, *_ = np.linalg.lstsq(A, t, rcond=None)
            p = np.column_stack([np.ones(len(part)), X[part]]) @ beta
            pred[part] = np.exp(p) if log_target else p
        out.append(metrics(y, pred))
    return {m: float(np.mean([o[m] for o in out])) for m in out[0]}


def main():
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
    col = lambda name: np.array([float(r[name]) for r in rows])
    y, L, B = col("actual_weight_kg"), col("body_length_cm"), col("body_width_cm")
    sex = np.array([1.0 if r["sex"] == "male" else 0.0 for r in rows])
    extras = {k: col(k) for k in ("keel_length_cm", "shank_length_cm", "thigh_circumference_cm", "wing_length_cm")}
    forms = {
        "baseline: mean weight": (np.zeros((len(y), 0)), True),
        "PRODUCTION  ln W ~ ln L + ln Wd": (np.column_stack([np.log(L), np.log(B)]), True),
        "linear  W ~ L + Wd": (np.column_stack([L, B]), False),
        "ln W ~ ln L only": (np.log(L)[:, None], True),
        "ln W ~ ln Wd only": (np.log(B)[:, None], True),
        "(*) + sex": (np.column_stack([np.log(L), np.log(B), sex]), True),
        "(*) all tape measures": (np.column_stack([np.log(L), np.log(B)] + [np.log(v) for v in extras.values()]), True),
        "(*) all tape measures + sex": (np.column_stack([np.log(L), np.log(B), sex] + [np.log(v) for v in extras.values()]), True),
    }
    print(f"n = {len(y)} birds, repeated 5-fold CV (20 repeats), mean of held-out folds")
    print(f"{'form':36s}{'MAE kg':>9}{'MAPE %':>9}{'RMSE kg':>9}{'R2':>8}{'100-MAPE':>10}")
    for name, (X, log_t) in forms.items():
        m = cv(X, y, log_t)
        print(f"{name:36s}{m['MAE_kg']:9.3f}{m['MAPE_%']:9.1f}{m['RMSE_kg']:9.3f}{m['R2']:8.2f}{m['100-MAPE']:10.1f}")


if __name__ == "__main__":
    main()
