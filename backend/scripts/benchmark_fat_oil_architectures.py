"""Leave-one-chicken-out benchmark of fat/oil architectures on the five research chickens (reproducible).

  A  direct linear         fat = linear(W), oil = linear(W), yield = oil/fat
  B  direct allometric     fat = a W^b,     oil = a W^b,     yield = oil/fat
  C  two-stage linear      fat = linear(W), yield = linear(W) (exact oil/fat ratios), oil = fat * yield / 100
  C2 two-stage allometric  fat = a W^b,     yield = linear(W), oil = fat * yield / 100
  C3 two-stage logit       fat = linear(W), yield = logistic(linear(W)) (bounded 0-100 %), oil = fat * yield / 100
  D/E feature-assisted     NOT EVALUATED: no verified photographs paired with the five extraction records exist.

Every candidate sees only the four other chickens when predicting the held-out one. Volume uses the researchers'
formula (oil g / 0.91). Selecting the "best" of several candidates from five chickens is itself optimistic: the
result is a development comparison, not independent validation.

Usage: python scripts/benchmark_fat_oil_architectures.py [--json PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import fat_oil_science as S  # noqa: E402
from services import fat_oil_training as T  # noqa: E402


def _logit_fit(x, y_pct):
    p = np.clip(np.asarray(y_pct, float) / 100.0, 1e-6, 1 - 1e-6)
    m = T.fit_ols(x, np.log(p / (1 - p)))
    return m


def _logit_predict(m, x):
    z = m["intercept"] + m["slope"] * np.atleast_1d(np.asarray(x, float))
    return 100.0 / (1.0 + np.exp(-z))


def architectures():
    def a(xtr, ftr, otr, x):
        return T.predict(T.fit_ols(xtr, ftr), x)[0], T.predict(T.fit_ols(xtr, otr), x)[0]

    def b(xtr, ftr, otr, x):
        return T.predict(T.fit_allometric(xtr, ftr), x)[0], T.predict(T.fit_allometric(xtr, otr), x)[0]

    def c(xtr, ftr, otr, x):
        f = T.predict(T.fit_ols(xtr, ftr), x)[0]
        y = T.predict(T.fit_ols(xtr, otr / ftr * 100), x)[0]
        return f, S.oil_mass_from_yield(f, y)

    def c2(xtr, ftr, otr, x):
        f = T.predict(T.fit_allometric(xtr, ftr), x)[0]
        y = T.predict(T.fit_ols(xtr, otr / ftr * 100), x)[0]
        return f, S.oil_mass_from_yield(f, y)

    def c3(xtr, ftr, otr, x):
        f = T.predict(T.fit_ols(xtr, ftr), x)[0]
        y = float(_logit_predict(_logit_fit(xtr, otr / ftr * 100), x)[0])
        return f, S.oil_mass_from_yield(f, y)

    return {"A direct linear": a, "B direct allometric": b, "C two-stage linear yield": c,
            "C2 allometric fat + linear yield": c2, "C3 two-stage logit yield": c3}


def loo(fn, w, fat, oil, weight_input=lambda v: v):
    rows = []
    for i in range(len(w)):
        keep = np.arange(len(w)) != i
        f, o = fn(w[keep], fat[keep], oil[keep], weight_input(w[i]))
        rows.append({"index": i, "pred_fat": float(f), "pred_oil": float(o),
                     "pred_yield": float(o / f * 100) if f > 0 else None, "pred_ml": float(S.oil_volume_ml(o))})
    return rows


def _m(actual, pred):
    a, p = np.asarray(actual, float), np.asarray(pred, float)
    e = np.abs(p - a)
    pct = e / np.abs(a) * 100
    return {"mae": float(e.mean()), "rmse": float(np.sqrt((e ** 2).mean())), "mape_pct": float(pct.mean()),
            "max_abs": float(e.max()), "within5": int((pct <= 5).sum()), "within10": int((pct <= 10).sum()),
            "within15": int((pct <= 15).sum())}


def evaluate(w, fat, oil):
    vol, yld = S.oil_volume_ml(oil), oil / fat * 100
    out = {}
    for name, fn in architectures().items():
        rows = loo(fn, w, fat, oil)
        ok = [r for r in rows if r["pred_fat"] > 0 and r["pred_oil"] >= 0 and r["pred_oil"] <= r["pred_fat"]]
        py = np.array([r["pred_yield"] for r in rows], float)
        out[name] = {
            "fat": _m(fat, [r["pred_fat"] for r in rows]), "oil_mass": _m(oil, [r["pred_oil"] for r in rows]),
            "oil_volume": _m(vol, [r["pred_ml"] for r in rows]),
            "yield_pp": {"mae_pp": float(np.abs(py - yld).mean()), "max_pp": float(np.abs(py - yld).max())},
            "coverage": len(ok) / len(rows), "physically_invalid": len(rows) - len(ok),
            "extrapolated_folds": int(sum(x < np.delete(w, i).min() or x > np.delete(w, i).max() for i, x in enumerate(w))),
            "rows": rows}
    return out


def chicken6_attribution(w, fat, oil):
    """How much of the reported Chicken 6 volume error is weight precision vs the regression's own residual."""
    i = int(np.where(np.isclose(w, 1.9))[0][0])
    fm, om = T.fit_ols(w, fat), T.fit_ols(w, oil)         # the shipped in-sample linear models
    actual_ml = float(S.oil_volume_ml(oil[i]))
    pred = lambda x: float(S.oil_volume_ml(T.predict(om, x)[0]))  # noqa: E731
    at_raw, at_trunc, at_round = pred(1.962), pred(float(S.truncate_weight_kg(1.962))), pred(round(1.962, 1))
    return {"actual_ml": actual_ml, "raw_1.962_ml": at_raw, "truncated_1.9_ml": at_trunc, "rounded_2.0_ml": at_round,
            "fat_raw_g": float(T.predict(fm, 1.962)[0]), "fat_truncated_g": float(T.predict(fm, 1.9)[0]),
            "error_raw_ml": at_raw - actual_ml, "error_truncated_ml": at_trunc - actual_ml,
            "share_from_weight_precision_pct": (at_raw - at_trunc) / (at_raw - actual_ml) * 100,
            "share_from_regression_residual_pct": (at_trunc - actual_ml) / (at_raw - actual_ml) * 100}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=T.DATASET_CSV)
    ap.add_argument("--json", default=None)
    args = ap.parse_args(argv)
    d = T.load_dataset(args.csv)
    w, fat, oil = (np.asarray(d[k], float) for k in ("weight_kg", "fat_g", "oil_g"))
    res = evaluate(w, fat, oil)
    print(f"{len(w)} independent chickens; leave-one-chicken-out; recorded weights are already one-decimal, so "
          f"truncation is the identity on this dataset (truncated==recorded: "
          f"{all(float(S.truncate_weight_kg(v)) == v for v in w)}).\n")
    hdr = f"{'architecture':34s} {'fat MAE':>8s} {'oil MAE':>8s} {'oil MAPE':>9s} {'yield MAE pp':>13s} {'vol MAE mL':>11s} {'vol RMSE':>9s} {'vol MAPE':>9s} {'vol max':>8s} {'5/10/15%':>9s} {'cov':>5s} {'invalid':>7s}"
    print(hdr)
    for n, r in res.items():
        v = r["oil_volume"]
        print(f"{n:34s} {r['fat']['mae']:8.3f} {r['oil_mass']['mae']:8.3f} {r['oil_mass']['mape_pct']:9.3f} "
              f"{r['yield_pp']['mae_pp']:13.3f} {v['mae']:11.3f} {v['rmse']:9.3f} {v['mape_pct']:9.3f} {v['max_abs']:8.3f} "
              f"{v['within5']}/{v['within10']}/{v['within15']:>3d} {r['coverage']:5.0%} {r['physically_invalid']:7d}")
    names = d["ids"]
    for n in ("A direct linear", "B direct allometric", "C two-stage linear yield"):
        print(f"\nLeave-one-chicken-out predictions: {n}")
        print(f"{'chicken':10s} {'kg':>4s} {'fat act/pred':>14s} {'oil act/pred':>14s} {'yield act/pred':>16s} {'mL act/pred':>14s}")
        for r in res[n]["rows"]:
            i = r["index"]
            print(f"{str(names[i]):10s} {w[i]:4.1f} {fat[i]:6.0f}/{r['pred_fat']:7.2f} {oil[i]:6.0f}/{r['pred_oil']:7.2f} "
                  f"{oil[i] / fat[i] * 100:7.2f}/{r['pred_yield']:7.2f} {S.oil_volume_ml(oil[i]):7.2f}/{r['pred_ml']:7.2f}")
    att = chicken6_attribution(w, fat, oil)
    print("\nChicken 6 volume error attribution (in-sample shipped linear model):")
    print(json.dumps({k: round(v, 3) for k, v in att.items()}, indent=2))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"results": {k: {kk: vv for kk, vv in v.items()} for k, v in res.items()}, "chicken6": att}, fh, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
