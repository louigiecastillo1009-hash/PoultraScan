"""Independent evaluation of previously UNSEEN chickens against predictions that were saved BEFORE extraction.

It never trains, fits, or recomputes a prediction. It compares two files you provide:

  predictions.jsonl  one JSON object per line, saved when the chicken was scanned (before the extraction result existed):
      chicken_id, predicted_at (ISO 8601), model_version, prediction_method, is_extrapolated,
      raw_weight_kg, processed_weight_kg, estimated_fat_g, estimated_oil_g, estimated_oil_yield_pct, estimated_oil_ml
  measurements.csv   the researchers' actual results, one row per chicken:
      chicken_id, measured_at (ISO 8601), live_weight_kg, collected_fat_g, extracted_oil_g
      optional: extracted_oil_ml, breed, age_days, sex, extraction_method

Leakage guards (the run is refused, not "corrected"):
  * a chicken whose id is in the model artifact's training_chicken_ids
  * a prediction saved AFTER its measurement date
  * duplicate chicken ids, or a prediction without a measurement (reported as pending, not evaluated)
Actual yield = extracted_oil_g / collected_fat_g * 100; actual volume = extracted_oil_g / 0.91 unless measured.

Usage: python scripts/evaluate_unseen_fat_oil.py --predictions P.jsonl --measurements M.csv [--json OUT.json]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from scripts.report_fat_oil_validation import metrics  # noqa: E402
from services import fat_oil_science as S  # noqa: E402
from services import fat_oil_training as T  # noqa: E402

REQUIRED_PRED = ("chicken_id", "predicted_at", "model_version", "estimated_fat_g", "estimated_oil_g")
REQUIRED_MEAS = ("chicken_id", "measured_at", "live_weight_kg", "collected_fat_g", "extracted_oil_g")


class EvaluationRefused(Exception):
    pass


def _when(text, what):
    try:
        t = dt.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        raise EvaluationRefused(f"{what}: not an ISO 8601 date: {text!r}") from None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def load_predictions(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if not line.strip():
                continue
            r = json.loads(line)
            missing = [k for k in REQUIRED_PRED if r.get(k) is None]
            if missing and r.get("status") not in ("unavailable", "UNAVAILABLE"):
                raise EvaluationRefused(f"predictions line {n}: missing {missing}")
            rows.append(r)
    return rows


def load_measurements(path):
    with open(path, encoding="utf-8", newline="") as fh:
        rd = csv.DictReader(fh)
        miss = [k for k in REQUIRED_MEAS if k not in (rd.fieldnames or [])]
        if miss:
            raise EvaluationRefused(f"measurements.csv: missing columns {miss}")
        return list(rd)


def training_ids(artifact_paths=(T.FAT_ARTIFACT, T.OIL_ARTIFACT, T.ALLOMETRIC_FAT_ARTIFACT, T.ALLOMETRIC_OIL_ARTIFACT)):
    ids = set()
    for p in artifact_paths:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                ids |= {str(i) for i in json.load(fh).get("training_chicken_ids", [])}
    return ids


def evaluate(preds, meas, trained_ids=None):
    trained_ids = training_ids() if trained_ids is None else {str(i) for i in trained_ids}
    mids = [str(m["chicken_id"]).strip() for m in meas]
    pids = [str(p["chicken_id"]).strip() for p in preds]
    for label, ids in (("measurements", mids), ("predictions", pids)):
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            raise EvaluationRefused(f"duplicate chicken ids in {label}: {sorted(dup)}")
    leaked = sorted(set(mids) & trained_ids)
    if leaked:
        raise EvaluationRefused(f"these chickens were used to train the model and cannot be independently evaluated: {leaked}")
    by_pred = {str(p["chicken_id"]).strip(): p for p in preds}
    rows, pending, unavailable = [], [i for i in pids if i not in mids], []
    for m in meas:
        cid = str(m["chicken_id"]).strip()
        p = by_pred.get(cid)
        if p is None:
            pending.append(cid)
            continue
        if p.get("estimated_oil_g") is None:
            unavailable.append(cid)
            continue
        if _when(p["predicted_at"], f"{cid} predicted_at") > _when(m["measured_at"], f"{cid} measured_at"):
            raise EvaluationRefused(f"{cid}: prediction was saved AFTER its measurement; it cannot be independent")
        fat, oil = float(m["collected_fat_g"]), float(m["extracted_oil_g"])
        if not (fat > 0 and 0 <= oil <= fat):
            raise EvaluationRefused(f"{cid}: implausible measurement (fat {fat} g, oil {oil} g)")
        ml = float(m["extracted_oil_ml"]) if m.get("extracted_oil_ml") not in (None, "") else float(S.oil_volume_ml(oil))
        rows.append({"chicken_id": cid, "model_version": p["model_version"], "method": p.get("prediction_method"),
                     "extrapolated": bool(p.get("is_extrapolated")), "raw_weight_kg": p.get("raw_weight_kg"),
                     "processed_weight_kg": p.get("processed_weight_kg"), "actual_weight_kg": float(m["live_weight_kg"]),
                     "actual_fat": fat, "pred_fat": float(p["estimated_fat_g"]), "actual_oil": oil, "pred_oil": float(p["estimated_oil_g"]),
                     "actual_yield": oil / fat * 100, "pred_yield": float(p.get("estimated_oil_yield_pct") or p["estimated_oil_g"] / p["estimated_fat_g"] * 100),
                     "actual_ml": ml, "pred_ml": float(p.get("estimated_oil_ml") or S.oil_volume_ml(p["estimated_oil_g"]))})
    n_total = len(rows) + len(unavailable)
    out = {"independent_chickens_evaluated": len(rows), "unavailable_predictions": len(unavailable), "pending_measurement": sorted(set(pending)),
           "coverage": (len(rows) / n_total) if n_total else None, "extrapolated": sum(r["extrapolated"] for r in rows),
           "physically_invalid": sum(not (0 <= r["pred_oil"] <= r["pred_fat"]) for r in rows),
           "model_versions": sorted({r["model_version"] for r in rows}), "rows": rows}
    if rows:
        a = lambda k: [r[k] for r in rows]  # noqa: E731
        py, ay = np.array(a("pred_yield")), np.array(a("actual_yield"))
        out.update(fat=metrics(a("actual_fat"), a("pred_fat")), oil_mass=metrics(a("actual_oil"), a("pred_oil")),
                   oil_volume=metrics(a("actual_ml"), a("pred_ml")),
                   yield_pp={"mae_pp": float(np.abs(py - ay).mean()), "max_pp": float(np.abs(py - ay).max()), "bias_pp": float((py - ay).mean())})
    out["note"] = ("Independent evaluation. Do not retrain or modify the evaluated model version from these results without a "
                   "separate, documented model-approval step.")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--measurements", required=True)
    ap.add_argument("--json", default=None)
    args = ap.parse_args(argv)
    try:
        res = evaluate(load_predictions(args.predictions), load_measurements(args.measurements))
    except EvaluationRefused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2
    print(f"independent chickens evaluated: {res['independent_chickens_evaluated']} | pending measurement: {res['pending_measurement']} | "
          f"unavailable: {res['unavailable_predictions']} | extrapolated: {res['extrapolated']} | invalid: {res['physically_invalid']}")
    if res["independent_chickens_evaluated"]:
        for k, u in (("fat", "g"), ("oil_mass", "g"), ("oil_volume", "mL")):
            m = res[k]
            print(f"  {k:10s} MAE {m['mae']:.3f} {u}  RMSE {m['rmse']:.3f}  MAPE {m['mape_pct']:.2f}%  max {m['max_abs']:.3f}  bias {m['bias_signed']:+.3f}")
        print(f"  yield      MAE {res['yield_pp']['mae_pp']:.3f} pp  max {res['yield_pp']['max_pp']:.3f} pp  bias {res['yield_pp']['bias_pp']:+.3f} pp")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
