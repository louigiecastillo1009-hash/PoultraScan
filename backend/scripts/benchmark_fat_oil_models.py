"""Leave-one-chicken-out validation, exploratory model comparison and weight-error sensitivity.

Writes datasets/chicken_oil/results/benchmark_report.json (separate from the fitted artifacts).

* Scenario A (measured live weight): leave-one-out on the five real records.
* Scenario B (predicted live weight): PENDING - needs photographs of the SAME experimental chickens. Nothing is
  matched by similar weight.
* Sensitivity: hypothetical weight errors pushed through the final fitted equations. This is a calculation, NOT an
  empirical accuracy test.
The candidate comparison is EXPLORATORY on five records; its ranking is not independent validation and no model is
chosen from it automatically (OLS stays the pre-declared baseline). Average oil yield is never a candidate.

Usage: python scripts/benchmark_fat_oil_models.py [--out PATH]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services import fat_oil_training as T  # noqa: E402

WEIGHT_ERRORS_G = (50, 100, 200, 300, 500)


def run() -> dict:
    d, meta = T.load_dataset(), T.load_metadata()
    x, density = d["weight_kg"], meta["research_density"]["value_g_per_ml"]
    report = {"dataset": {"id": meta["dataset_id"], "sha256": T.sha256(T.DATASET_CSV), "records": len(x)},
              "scenario_a_measured_weight": {}, "exploratory_model_comparison": {}, "individual_yield": {},
              "sensitivity_hypothetical_weight_error": {}, "scenario_b_predicted_weight": {
                  "status": "PENDING",
                  "reason": "No verified photographs of the experimental chickens are linked to these oil records."},
              "caveats": [
                  "Five records: these are not independent production accuracy figures.",
                  "Extreme-weight folds (1.6 kg and 2.5 kg) extrapolate beyond their 4-chicken training range.",
                  "R2 is not a percentage accuracy; the research score is 100 - MAPE."]}
    folds = {}
    for task, y in (("fat", d["fat_g"]), ("oil", d["oil_g"])):
        folds[task] = T.leave_one_out(x, y, T.fit_ols)
        report["scenario_a_measured_weight"][task] = {
            "method": "OLS, leave-one-chicken-out", "summary": T.summarize(folds[task]),
            "per_chicken": [{"chicken_id": d["ids"][f["held_out_index"]], "live_weight_kg": f["x"],
                             "actual_g": f["actual"], "held_out_predicted_g": round(f["predicted"], 2),
                             "extrapolated": f["extrapolated"]} for f in folds[task]]}
        report["exploratory_model_comparison"][task] = {
            name: T.summarize(T.leave_one_out(x, y, fitter)) for name, fitter in T.FITTERS.items()}
    # volume derived from held-out oil mass with the research density
    vol = [{"actual_ml": float(a), "predicted_ml": float(p)} for a, p in
           zip(T.volume_ml(d["oil_g"], density), T.volume_ml([f["predicted"] for f in folds["oil"]], density))]
    report["scenario_a_measured_weight"]["oil_volume_ml"] = {
        "density_g_per_ml": density,
        "summary": T.summarize([{"actual": v["actual_ml"], "predicted": v["predicted_ml"]} for v in vol])}
    # individual yield from the independently predicted held-out fat and oil
    fat_p = np.array([f["predicted"] for f in folds["fat"]]); oil_p = np.array([f["predicted"] for f in folds["oil"]])
    yp, ya = T.yield_pct(oil_p, fat_p), T.yield_pct(d["oil_g"], d["fat_g"])
    report["individual_yield"] = {"evaluation": T.summarize(
        [{"actual": float(a), "predicted": float(p)} for a, p in zip(ya, yp)]),
        "note": "Backend diagnostic only; not shown in the app. It is a ratio of two independent predictions."}
    # sensitivity on the final all-five fits (hypothetical, not empirical)
    fat_m, oil_m = T.fit_ols(x, d["fat_g"]), T.fit_ols(x, d["oil_g"])
    lo, hi = float(x.min()), float(x.max())
    for w in (1.6, 2.0, 2.5):
        rows = []
        for err in WEIGHT_ERRORS_G:
            for sign in (-1, 1):
                w2 = w + sign * err / 1000.0
                inside = lo <= w2 <= hi
                f2, o2 = float(T.predict(fat_m, w2)[0]), float(T.predict(oil_m, w2)[0])
                rows.append({"weight_error_g": sign * err, "weight_used_kg": round(w2, 3),
                             "inside_supported_range": inside,
                             "fat_change_g": round(f2 - float(T.predict(fat_m, w)[0]), 2),
                             "oil_change_g": round(o2 - float(T.predict(oil_m, w)[0]), 2),
                             "oil_volume_change_ml": round((o2 - float(T.predict(oil_m, w)[0])) / density, 2)})
        report["sensitivity_hypothetical_weight_error"][f"true_weight_{w}kg"] = rows
    report["sensitivity_hypothetical_weight_error"]["per_100g_weight_error"] = {
        "fat_g": round(fat_m["slope"] * 0.1, 2), "oil_g": round(oil_m["slope"] * 0.1, 2),
        "oil_ml": round(oil_m["slope"] * 0.1 / density, 2),
        "label": "calculated sensitivity, NOT measured accuracy"}
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(T.RESULTS_DIR, "benchmark_report.json"))
    args = ap.parse_args(argv)
    report = run()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
        fh.write("\n")
    for task in ("fat", "oil"):
        s = report["scenario_a_measured_weight"][task]["summary"]
        print(f"{task}: MAE {s['mae']:.4f} g  RMSE {s['rmse']:.4f} g  MAPE {s['mape_pct']:.4f}%  "
              f"max|err| {s['max_abs_error']:.2f} g ({s['max_pct_error']:.2f}%)  score {s['research_score_100_minus_mape']:.4f}%")
    print("exploratory comparison (MAPE %):")
    for task in ("fat", "oil"):
        print("  ", task, {k: round(v["mape_pct"], 3) for k, v in report["exploratory_model_comparison"][task].items()})
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
