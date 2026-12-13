"""Validation report for the five research chickens, with the three evaluation kinds kept strictly apart.

  A  Full-dataset FITTED: the shipped models (all five chickens) run through the real engine on each recorded weight.
     In-sample. Verifies deployed behaviour and arithmetic; it is NOT generalisation evidence.
  B  Leave-one-chicken-out: each chicken is predicted by a model fitted on the other four (direct linear, the model used
     inside the observed range). Preliminary generalisation estimate on five chickens; no artifact is modified.
  C  Real photograph scans: UNAVAILABLE, no verified photographs of these chickens exist in the repository.

Usage: python scripts/report_fat_oil_validation.py [--json PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts import benchmark_fat_oil_architectures as arch  # noqa: E402
from services import fat_oil_engine as eng  # noqa: E402
from services import fat_oil_science as S  # noqa: E402
from services import fat_oil_training as T  # noqa: E402

TARGETS = {  # development targets, NOT scientific guarantees
    "fat_mape_pct": 10.0, "volume_mape_pct": 10.0, "share_within_10pct_volume": 0.80,
    "yield_mae_pp": 2.0, "physically_invalid": 0,
}


def metrics(act, pred):
    a, p = np.asarray(act, float), np.asarray(pred, float)
    e = p - a
    pct = np.abs(e) / np.abs(a) * 100
    return {"mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean())), "mape_pct": float(pct.mean()),
            "max_abs": float(np.abs(e).max()), "bias_signed": float(e.mean()),
            "within5": int((pct <= 5).sum()), "within10": int((pct <= 10).sum()), "within15": int((pct <= 15).sum())}


def fitted_rows(d):
    rows = []
    for i, w in enumerate(d["weight_kg"]):
        r = eng.estimate_fat_oil(float(w), 0.0, "scale_reading")
        rows.append({"index": i, "available": r["status"] == "OK", "extrapolated": bool(r["is_extrapolated"]),
                     "pred_fat": r["estimated_fat_g"], "pred_oil": r["estimated_oil_g"],
                     "pred_yield": r["estimated_oil_yield_pct"], "pred_ml": r["estimated_oil_ml"]})
    return rows


def summarise(d, rows):
    fat, oil = np.asarray(d["fat_g"], float), np.asarray(d["oil_g"], float)
    ok = [r for r in rows if r.get("available", True) and r["pred_fat"] is not None]
    idx = [r["index"] for r in ok]
    vol, yld = S.oil_volume_ml(oil), oil / fat * 100
    invalid = sum(1 for r in ok if not (0 <= r["pred_oil"] <= r["pred_fat"]))
    py = np.array([r["pred_yield"] for r in ok], float)
    return {"n_chickens": len(rows), "coverage": len(ok) / len(rows), "unavailable": len(rows) - len(ok),
            "physically_invalid": invalid, "extrapolated": sum(bool(r.get("extrapolated")) for r in rows),
            "fat": metrics(fat[idx], [r["pred_fat"] for r in ok]), "oil_mass": metrics(oil[idx], [r["pred_oil"] for r in ok]),
            "oil_volume": metrics(vol[idx], [r["pred_ml"] for r in ok]),
            "yield_pp": {"mae_pp": float(np.abs(py - yld[idx]).mean()), "max_pp": float(np.abs(py - yld[idx]).max()),
                         "bias_pp": float((py - yld[idx]).mean())}}


def table(d, rows, title):
    print(f"\n{title}")
    print(f"{'chicken':10s} {'kg':>4s} | {'fat act':>7s} {'pred':>8s} {'err%':>6s} | {'oil act':>7s} {'pred':>7s} {'err%':>6s} | "
          f"{'yld act':>7s} {'pred':>6s} {'pp':>6s} | {'mL act':>7s} {'pred':>7s} {'err%':>6s}")
    for r in rows:
        i = r["index"]
        f, o, y, v = d["fat_g"][i], d["oil_g"][i], d["oil_g"][i] / d["fat_g"][i] * 100, S.oil_volume_ml(d["oil_g"][i])
        if r["pred_fat"] is None:
            print(f"{str(d['ids'][i]):10s} {d['weight_kg'][i]:4.1f} | UNAVAILABLE")
            continue
        print(f"{str(d['ids'][i]):10s} {d['weight_kg'][i]:4.1f} | {f:7.0f} {r['pred_fat']:8.2f} {(r['pred_fat'] - f) / f * 100:+6.1f} | "
              f"{o:7.0f} {r['pred_oil']:7.2f} {(r['pred_oil'] - o) / o * 100:+6.1f} | {y:7.2f} {r['pred_yield']:6.2f} {r['pred_yield'] - y:+6.2f} | "
              f"{v:7.2f} {r['pred_ml']:7.2f} {(r['pred_ml'] - v) / v * 100:+6.1f}")


def show(name, s):
    f, o, v, y = s["fat"], s["oil_mass"], s["oil_volume"], s["yield_pp"]
    print(f"\n{name}: n={s['n_chickens']} coverage={s['coverage']:.0%} unavailable={s['unavailable']} invalid={s['physically_invalid']} "
          f"extrapolated={s['extrapolated']}")
    for lab, m, u in (("fat g", f, "g"), ("oil mass g", o, "g"), ("oil volume mL", v, "mL")):
        print(f"  {lab:14s} MAE {m['mae']:.3f}  RMSE {m['rmse']:.3f}  MAPE {m['mape_pct']:.3f}%  max {m['max_abs']:.3f}  "
              f"bias {m['bias_signed']:+.3f}  within5/10/15% {m['within5']}/{m['within10']}/{m['within15']} of {s['n_chickens']}")
    print(f"  yield          MAE {y['mae_pp']:.3f} pp  max {y['max_pp']:.3f} pp  bias {y['bias_pp']:+.3f} pp")


def targets(name, s):
    n = s["n_chickens"]
    checks = [("fat MAPE <= 10%", s["fat"]["mape_pct"] <= TARGETS["fat_mape_pct"]),
              ("oil volume MAPE <= 10%", s["oil_volume"]["mape_pct"] <= TARGETS["volume_mape_pct"]),
              (">= 80% of chickens within +-10% volume", s["oil_volume"]["within10"] / n >= TARGETS["share_within_10pct_volume"]),
              ("yield MAE <= ~2 pp", s["yield_pp"]["mae_pp"] <= TARGETS["yield_mae_pp"]),
              ("zero physically invalid", s["physically_invalid"] == 0)]
    print(f"  development targets ({name}): " + "; ".join(f"{c}: {'MET' if ok else 'NOT MET'}" for c, ok in checks))
    return {c: ok for c, ok in checks}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=T.DATASET_CSV)
    ap.add_argument("--json", default=None)
    args = ap.parse_args(argv)
    os.environ.setdefault("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "false")
    d = T.load_dataset(args.csv)
    w, fat, oil = (np.asarray(d[k], float) for k in ("weight_kg", "fat_g", "oil_g"))
    A = fitted_rows(d)
    B = arch.loo(arch.architectures()["A direct linear"], w, fat, oil)
    for r in B:
        r.update(available=True, extrapolated=bool(w[r["index"]] < np.delete(w, r["index"]).min() or w[r["index"]] > np.delete(w, r["index"]).max()))
    sA, sB = summarise(d, A), summarise(d, B)
    table(d, A, "EVALUATION A - full-dataset FITTED (in-sample, shipped models via the real engine; NOT generalisation)")
    show("A fitted", sA)
    table(d, B, "EVALUATION B - LEAVE-ONE-CHICKEN-OUT (direct linear; each chicken excluded from its own training)")
    show("B leave-one-chicken-out", sB)
    print("\nEVALUATION C - real photograph scans: UNAVAILABLE. No verified photographs of the five research chickens exist in "
          "the repository (datasets/chicken_oil holds only the CSV and metadata). Not substituted with unrelated images.")
    print("\nDevelopment targets (NOT scientific guarantees; n = 5, selected on the same data):")
    tA, tB = targets("A, in-sample", sA), targets("B, leave-one-out", sB)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"fitted": sA, "leave_one_out": sB, "targets": TARGETS, "targets_met": {"fitted": tA, "loo": tB},
                       "photo_scans": "UNAVAILABLE"}, fh, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
