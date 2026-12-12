"""Leave-one-chicken-out evaluation of low-dimensional weight regressions on the real chicken-on-scale photos.

    python scripts/evaluate_weight_regression.py [--out datasets/chicken_weight] [--include-pending]

Inputs: labels.csv (Branch A), features/features.csv (Branch B), reviews.json (mask QC). The two branches only meet
here, by sample id, after features were produced without any access to labels. The candidate list is fixed in
this file (no search), every candidate is reported, and the mean/median baselines are always shown. Results are
a PILOT on a handful of birds: they cannot approve a production model.
Writes results/evaluation.{json,md} and results/per_sample.csv.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from services import research_dataset as rd  # noqa: E402
from services import research_regression as rr  # noqa: E402

# name -> (feature list, comment). Fixed in advance. ref_* needs the same scale visible: NOT available scale-free.
CANDIDATES = {
    "size_area": (["mask_area_frac"], "silhouette area / image (distance-confounded)"),
    "size_length": (["mask_long_frac"], "silhouette length / image (distance-confounded)"),
    "shape_aspect": (["mask_aspect"], "length-to-width ratio only (scale-free)"),
    "area_plus_aspect": (["mask_area_frac", "mask_aspect"], "size + shape"),
    "area_plus_depth": (["mask_area_frac", "depth_separation"], "size + relative depth separation"),
    "ref_length": (["ref_long"], "length / scale-LCD size (same device in view; scale-free scans cannot use it)"),
    "ref_area": (["ref_area"], "area / scale-LCD size^2 (same device in view; scale-free scans cannot use it)"),
    "ref_area_plus_aspect": (["ref_area", "mask_aspect"], "reference area + shape"),
}


def load_rows(out: str, include_pending: bool):
    labels = rd.load_labels(os.path.join(out, "labels.csv"))
    reviews = json.load(open(os.path.join(out, "reviews.json"), encoding="utf-8")) if os.path.isfile(os.path.join(out, "reviews.json")) else {}
    with open(os.path.join(out, "features", "features.csv"), newline="", encoding="utf-8") as fh:
        feats = {r["sample_id"]: r for r in csv.DictReader(fh)}
    allowed = {"VERIFIED"} | ({"PENDING_REVIEW"} if include_pending else set())
    rows, excluded = [], []
    for sid, lab in sorted(labels.items()):
        f = feats.get(sid, {})
        why = None
        if lab.get("label_status") not in allowed:
            why = f"label_{lab.get('label_status') or 'MISSING'}"
        elif rd.to_float(lab.get("actual_kg")) is None:
            why = "no_label_value"
        elif f.get("segmentation") != "reliable":
            why = "no_reliable_chicken_mask"
        elif not (reviews.get(sid) or {}).get("mask_ok", True):
            why = "mask_failed_visual_review"
        if why:
            excluded.append({"sample_id": sid, "reason": why})
            continue
        row = {"id": sid, "actual_kg": rd.to_float(lab["actual_kg"])}
        for k, v in f.items():
            row[k] = rd.to_float(v) if k not in ("sample_id", "framing", "segmentation", "touches_edge", "depth_error") else v
        rows.append(row)
    return rows, excluded, len(labels)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--include-pending", action="store_true", help="sensitivity run: also use single-reader labels")
    args = ap.parse_args(argv)
    rows, excluded, total = load_rows(args.out, args.include_pending)
    results = []
    for model in ("mean", "median"):
        results.append({"candidate": f"baseline_{model}", "comment": "training-fold average (not a proposed method)",
                        **rr.loo_evaluate(rows, [], model)})
    for name, (feats, comment) in CANDIDATES.items():
        for model in ("linear", "ridge"):
            results.append({"candidate": f"{name}:{model}", "comment": comment, **rr.loo_evaluate(rows, feats, model)})
    mean_mape = next(r["metrics"]["mape_pct"] for r in results if r["candidate"] == "baseline_mean" and r["metrics"])
    for r in results:
        r["beats_mean_baseline"] = bool(r.get("metrics") and r["candidate"] != "baseline_mean"
                                        and r["metrics"]["mape_pct"] < mean_mape)
    summary = {"photos_total_unique": total, "eligible_n": len(rows), "excluded": excluded,
               "label_policy": "VERIFIED + PENDING_REVIEW (sensitivity)" if args.include_pending else "VERIFIED only",
               "validation": "leave-one-chicken-out (each photo treated as its own chicken: identity unknown)",
               "caveat": "pilot on very few birds; not evidence of production accuracy", "results": results}
    tag = "_pending" if args.include_pending else ""
    os.makedirs(os.path.join(args.out, "results"), exist_ok=True)
    json.dump(summary, open(os.path.join(args.out, "results", f"evaluation{tag}.json"), "w", encoding="utf-8"), indent=1)

    lines = [f"# Weight regression pilot ({summary['label_policy']})", "",
             f"Photos: {total} unique | eligible: {len(rows)} | excluded: {len(excluded)} | {summary['validation']}", "",
             "| candidate | n | MAPE % | accuracy score % | MAE kg | RMSE kg | median APE % | max APE % | bias kg | over/under | beats mean? |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        m = r.get("metrics")
        if not m:
            lines.append(f"| {r['candidate']} | {r['n_predicted']} | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |")
            continue
        lines.append(f"| {r['candidate']} | {m['n']} | {m['mape_pct']:.1f} | {m['scanner_accuracy_score_pct']:.1f} | {m['mae']:.3f} | "
                     f"{m['rmse']:.3f} | {r['median_ape_pct']:.1f} | {r['max_ape_pct']:.1f} | {r['bias_kg']:+.3f} | "
                     f"{r['overestimates']}/{r['underestimates']} | {'yes' if r['beats_mean_baseline'] else 'no'} |")
    lines += ["", "Excluded: " + (", ".join(f"{e['sample_id']} ({e['reason']})" for e in excluded) or "none")]
    open(os.path.join(args.out, "results", f"evaluation{tag}.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    with open(os.path.join(args.out, "results", f"per_sample{tag}.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        names = [r["candidate"] for r in results]
        wr.writerow(["sample_id", "actual_kg"] + names)
        for row in rows:
            wr.writerow([row["id"], row["actual_kg"]] + [r["predictions"].get(row["id"], "") for r in results])
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
