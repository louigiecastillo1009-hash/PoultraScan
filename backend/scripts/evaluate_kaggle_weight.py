"""Chicken-level, leakage-safe evaluation of silhouette -> live-weight regression on the Kaggle top-view videos.

    python scripts/evaluate_kaggle_weight.py [--out datasets/chicken_weight/results] [--seed 0]

Design (fixed in advance, nothing is tuned against the held-out chickens):
  * Unit of evaluation = one CHICKEN (group_id). Frames of one chicken are aggregated first (median of the features of
    the eligible frames, or the single most confident frame) so a bird with more frames cannot dominate.
  * Leave-one-chicken-out via services.research_regression.loo_evaluate: the held-out bird's frames never reach the
    fit, and feature scaling / ridge alpha are fitted inside each training fold only.
  * Frame eligibility keeps production validation: strict = detector framing READY, reliable segmentation, bird not
    touching the frame edge, exactly one detection. Rejected frames are counted by reason, never silently dropped.
  * Six pre-declared configurations are ALL reported (no cherry-picking); with this few chickens, differences between
    them are within noise and a bootstrap interval is shown.
  * Cross-dataset: models fitted on ALL Kaggle chickens are applied, unchanged, to the local verified smartphone photos
    (a different camera view): a domain-shift test, not tuning. Local photos are not used for fitting here.
Nothing is approved or activated. Kaggle pixel features are dimensionless fractions; there is NO calibration.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from services import research_regression as rr  # noqa: E402
from services.eval_metrics import absolute_percentage_error, regression_metrics  # noqa: E402

CONFIGS = {   # name -> (features, model)
    "A_baseline_mean": ([], "mean"), "A_baseline_median": ([], "median"),
    "E_area_ridge": (["mask_area_frac"], "ridge"),
    "E_area_aspect_ridge": (["mask_area_frac", "mask_aspect"], "ridge"),
    "E_long_short_ridge": (["mask_long_frac", "mask_short_frac"], "ridge"),
    "G_area_aspect_depth_ridge": (["mask_area_frac", "mask_aspect", "depth_separation"], "ridge"),
}
THRESHOLDS = (5, 10, 15)


def _f(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def frame_status(r, strict=True):
    """(eligible, reason). Reasons mirror the production validation vocabulary."""
    if r["segmentation"] == "none":
        return False, "no_chicken_detected"
    if r["segmentation"] != "reliable":
        return False, "segmentation_unreliable"
    if r.get("touches_edge"):
        return False, "touches_frame_edge"
    if str(r.get("multiple_detections")).lower() == "true":
        return False, "multiple_detections"
    if strict and r["framing"] != "READY":
        return False, f"framing_{r['framing'].lower()}"
    return True, ""


def aggregate(frames, features, how):
    """One row per chicken from its eligible frames."""
    by = collections.defaultdict(list)
    for fr in frames:
        by[fr["group_id"]].append(fr)
    rows = []
    for g, items in sorted(by.items()):
        if how == "single":
            items = [max(items, key=lambda x: _f(x["detector_confidence"]) or 0)]
        row = {"id": g, "group": g, "actual_kg": float(items[0]["actual_kg"]), "n_frames": len(items),
               "fps": items[0]["fps"]}
        for f in features:
            vals = [v for v in (_f(i.get(f)) for i in items) if v is not None and v > 0]
            row[f] = float(np.median(vals)) if vals else None
        rows.append(row)
    return rows


def spread(actual, pred, seed, n_boot=2000):
    a, p = np.array(actual), np.array(pred)
    ape = np.abs(p - a) / a * 100
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), (n_boot, len(a)))
    mape, w10 = ape[idx].mean(1), (ape[idx] <= 10).mean(1) * 100
    return {"mape_ci95": [float(np.percentile(mape, 2.5)), float(np.percentile(mape, 97.5))],
            "within10_ci95": [float(np.percentile(w10, 2.5)), float(np.percentile(w10, 97.5))]}


def summarise(res, seed):
    preds = res["predictions"]
    if res.get("metrics") is None:
        return {"n": res["n_predicted"], "status": "INSUFFICIENT_DATA"}
    act = {r_id: None for r_id in preds}
    return act


def evaluate(rows, features, model, seed, n_labelled):
    res = rr.loo_evaluate(rows, features, model, groups=[r["group"] for r in rows])
    preds = res["predictions"]
    actual = {r["id"]: r["actual_kg"] for r in rows}
    out = {"features": features, "model": model, "n_chickens_evaluated": res["n_predicted"],
           "coverage_of_labelled_chickens": res["n_predicted"] / n_labelled}
    if res.get("metrics"):
        a = [actual[k] for k in preds]
        p = [preds[k] for k in preds]
        ape = [absolute_percentage_error(x, y) for y, x in zip(a, p)]
        out.update({
            "mae_kg": res["metrics"]["mae"], "rmse_kg": res["metrics"]["rmse"], "mape_pct": res["metrics"]["mape_pct"],
            "research_score_100_minus_mape": res["metrics"]["scanner_accuracy_score_pct"],
            "median_abs_error_kg": float(np.median(np.abs(np.array(p) - np.array(a)))),
            "max_abs_error_kg": float(np.max(np.abs(np.array(p) - np.array(a)))), "max_ape_pct": max(ape),
            "r2_not_a_percentage": res["metrics"]["r2"], "bias_kg": res["bias_kg"],
            **{f"within_{t}pct": float(np.mean([x <= t for x in ape]) * 100) for t in THRESHOLDS},
            **spread(a, p, seed)})
        out["per_chicken"] = [{"group": k, "actual_kg": actual[k], "predicted_kg": preds[k],
                               "ape_pct": round(e, 2)} for k, e in zip(preds, ape)]
    return out


def fit_apply(train, test, features, model):
    """Fit on `train` rows (log-log ridge/linear, scaling inside), predict `test` rows."""
    y = np.log(np.array([r["actual_kg"] for r in train]))
    if not features or model in ("mean", "median"):
        c = (np.mean if model == "mean" else np.median)(y)
        return {r["id"]: float(math.exp(c)) for r in test}
    X = np.log(np.array([[r[f] for f in features] for r in train]))
    Z, mean, std = rr._design(X)
    alpha = rr._inner_alpha(X, y, (0.1, 1.0, 10.0)) if model == "ridge" else 0.0
    coef = rr._fit_ridge(Z, y, alpha)
    out = {}
    for r in test:
        vals = [r.get(f) for f in features]
        if any(v is None or not math.isfinite(v) or v <= 0 for v in vals):
            continue
        out[r["id"]] = float(math.exp(rr._predict(coef, (np.log(np.array(vals)) - mean) / std)))
    return out


def local_rows(base):
    """Local smartphone photos with VERIFIED scale labels (side/oblique views). Used for testing only."""
    labels = {r["sample_id"]: r for r in read(os.path.join(base, "labels.csv"))}
    feats = {r["sample_id"]: r for r in read(os.path.join(base, "features", "features.csv"))}
    rows = []
    for sid, lab in labels.items():
        f = feats.get(sid)
        if not f or lab["label_status"] != "VERIFIED" or lab["exclusion_reason"] or f["segmentation"] != "reliable":
            continue
        row = {"id": sid, "group": sid, "actual_kg": float(lab["actual_kg"])}
        for k in ("mask_area_frac", "mask_aspect", "mask_long_frac", "mask_short_frac", "depth_separation"):
            row[k] = _f(f.get(k))
        rows.append(row)
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)
    base = args.base
    manifest = {r["group_id"]: r for r in read(os.path.join(base, "manifests", "kaggle_video_manifest.csv"))
                if r["training_eligibility"] == "ELIGIBLE"}
    frames_idx = {r["frame_id"]: r for r in read(os.path.join(base, "manifests", "kaggle_frames_index.csv"))}
    feats = read(os.path.join(base, "features", "kaggle_features.csv"))
    frames = [{**frames_idx[f["frame_id"]], **f} for f in feats if f["frame_id"] in frames_idx]
    n_labelled, n_frames = len(manifest), len(frames)
    report = {"seed": args.seed, "labelled_chickens_groups": n_labelled, "frames_processed": n_frames,
              "validation": "leave-one-chicken-out; scaling/alpha fitted inside each training fold",
              "caveats": ["Weights are the researchers' filename labels; their measurement method is undocumented.",
                          "Top-view, uncalibrated, camera height unknown: features are dimensionless fractions.",
                          "39-45 chickens: intervals are wide and configuration differences are within noise."]}
    # frame-level rejection (detector coverage) - overall and per eligibility policy
    for policy, strict in (("strict_production_like", True), ("relaxed_exploratory", False)):
        reasons = collections.Counter()
        ok = []
        for fr in frames:
            e, why = frame_status(fr, strict)
            (ok.append(fr) if e else reasons.update([why]))
        by_group = {g for g in (f["group_id"] for f in ok)}
        report[f"frame_eligibility_{policy}"] = {
            "eligible_frames": len(ok), "rejected_frames": n_frames - len(ok),
            "rejection_rate": (n_frames - len(ok)) / n_frames if n_frames else None,
            "rejection_reasons": dict(reasons), "chickens_with_at_least_one_eligible_frame": len(by_group),
            "chickens_without_any_eligible_frame": sorted(set(manifest) - by_group)}
        report[f"results_{policy}"] = {}
        for how in ("median_of_frames", "single_best_frame"):
            all_features = sorted({f for fs, _ in CONFIGS.values() for f in fs})
            rows = aggregate(ok, all_features, "single" if how == "single_best_frame" else "median")
            report[f"results_{policy}"][how] = {
                name: evaluate(rows, fs, m, args.seed, n_labelled) for name, (fs, m) in CONFIGS.items()}
    # cross-dataset: all-Kaggle fit -> local verified smartphone photos (domain-shift test; no tuning on local data)
    strict_rows = aggregate([fr for fr in frames if frame_status(fr, True)[0]],
                            sorted({f for fs, _ in CONFIGS.values() for f in fs}), "median")
    local = local_rows(base)
    cross = {"n_local_verified_photos": len(local), "note": "Kaggle = top view; local = handheld side/oblique view. "
             "Different camera geometry: pixel-fraction features are not equivalent. Reported to measure that shift.",
             "results": {}}
    for name, (fs, m) in CONFIGS.items():
        train = [r for r in strict_rows if all(r.get(f) for f in fs)]
        test = [r for r in local if all(r.get(f) for f in fs)]
        preds = fit_apply(train, test, fs, m) if len(train) >= 5 and test else {}
        entry = {"n_train_chickens": len(train), "n_tested": len(preds)}
        if len(preds) >= 2:
            act = [r["actual_kg"] for r in local if r["id"] in preds]
            pr = [preds[r["id"]] for r in local if r["id"] in preds]
            mt = regression_metrics(act, pr)
            entry.update(mae_kg=mt["mae"], mape_pct=mt["mape_pct"],
                         within_10pct=float(np.mean([absolute_percentage_error(p, a) <= 10 for a, p in zip(act, pr)]) * 100),
                         predictions={r["id"]: round(preds[r["id"]], 3) for r in local if r["id"] in preds})
        cross["results"][name] = entry
    report["cross_dataset_kaggle_to_local"] = cross
    # distribution of the labelled chickens vs the fat/oil research range
    ws = [float(r["actual_kg"]) for r in manifest.values()]
    report["weights_vs_fat_oil_range"] = {"chickens_in_1.6_2.5kg": sum(1.6 <= w <= 2.5 for w in ws), "of": len(ws)}
    out_dir = os.path.join(base, "results")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "kaggle_weight_evaluation.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", path)
    for policy in ("strict_production_like", "relaxed_exploratory"):
        e = report[f"frame_eligibility_{policy}"]
        print(f"\n[{policy}] eligible frames {e['eligible_frames']}/{n_frames}, chickens covered "
              f"{e['chickens_with_at_least_one_eligible_frame']}/{n_labelled}; rejections {e['rejection_reasons']}")
        for how, res in report[f"results_{policy}"].items():
            print(f"  {how}")
            for name, r in res.items():
                if "mape_pct" in r:
                    print(f"    {name:28s} n={r['n_chickens_evaluated']:2d} MAE {r['mae_kg']:.3f} kg  MAPE {r['mape_pct']:5.1f}%  "
                          f"±10%: {r['within_10pct']:4.0f}%  (MAPE CI {r['mape_ci95'][0]:.1f}-{r['mape_ci95'][1]:.1f})")
                else:
                    print(f"    {name:28s} {r.get('status', 'no result')} n={r['n_chickens_evaluated']}")
    print("\n[cross-dataset Kaggle -> local verified photos]", cross["n_local_verified_photos"], "photos")
    for name, r in cross["results"].items():
        print(f"    {name:28s}", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "predictions"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
