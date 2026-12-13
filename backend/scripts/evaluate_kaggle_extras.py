"""EXPLORATORY follow-ups to scripts/evaluate_kaggle_weight.py, reported SEPARATELY from its six pre-declared configurations.

    python scripts/evaluate_kaggle_extras.py [--live] [--max-live N] [--seed 0]

Why separate: the six declared configurations are the pre-registered comparison. Anything below is a post-hoc family of
additional experiments on the same 39-45 chickens, so a "best" entry here is a hypothesis for new data, NOT validated
accuracy (multiple comparisons). Every experiment is listed and reported; none is selected automatically.

 1. extra feature sets  (shape/compactness/depth statistics), same leave-one-chicken-out, same eligible frames.
 2. NOT_APPLICABLE items stated explicitly (calibrated cm, anatomical landmarks, existing marker-based regression):
    this dataset has no marker, no camera height, and top-view birds have no usable side landmarks.
 3. --live: Gemini/OpenRouter photo-only baseline through the project's own orchestrator, on chicken-only masked crops
    (background greyed out, no filename/label/scale in the prompt - checked by assert_prompt_leak_free). Provider
    outages are UNAVAILABLE, never errors, and are excluded from error metrics but shown as coverage.
 4. downstream sensitivity of the research fat/oil engine to the measured weight error (calculation, not accuracy).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from scripts import evaluate_kaggle_weight as ev  # noqa: E402

EXTRA = {   # all pre-listed here before running; all reported
    "X1_area_solidity": (["mask_area_frac", "mask_solidity"], "ridge"),
    "X2_area_boxfill": (["mask_area_frac", "mask_box_fill"], "ridge"),
    "X3_area_aspect_solidity": (["mask_area_frac", "mask_aspect", "mask_solidity"], "ridge"),
    "X4_area_aspect_depthmedian": (["mask_area_frac", "mask_aspect", "depth_median"], "ridge"),
    "X5_area_aspect_depth_texture": (["mask_area_frac", "mask_aspect", "depth_std", "depth_gradient"], "ridge"),
    "X6_long_ridge": (["mask_long_frac"], "ridge"),
    "X7_area_aspect_linear": (["mask_area_frac", "mask_aspect"], "linear"),
}
NOT_APPLICABLE = {
    "calibrated_physical_dimensions": "no reference marker and unknown camera height in the Kaggle videos",
    "anatomical_landmark_proportions": "landmark service is trained for side/oblique views; not valid on top-view silhouettes",
    "existing_poultry_scan_regression": "needs a calibrated body length/width (cm) from a marker: unavailable for these frames",
    "original_kaggle_pretrained_model": "feature table, feature names and normalisation statistics are not in the dataset",
}


def best_frames(frames):
    """The single most confident eligible frame per chicken (strict policy)."""
    best = {}
    for fr in frames:
        if ev.frame_status(fr, True)[0]:
            c = ev._f(fr["detector_confidence"]) or 0
            if fr["group_id"] not in best or c > best[fr["group_id"]][0]:
                best[fr["group_id"]] = (c, fr)
    return {g: fr for g, (c, fr) in best.items()}


def live_photo_only(best, base, max_n, seed):
    """Primary-vision photo-only baseline on chicken-only crops. Returns {group: outcome}."""
    from scan_cv import enrich  # noqa: F401  (ensures production segmentation is importable)
    from scan_cv.pipeline import analyze
    from scripts import benchmark_weight_models as bm
    from services import research_dataset as rd
    from services.scan_validation_service import prepare_image
    from scan_cv.enrich import contour_mask
    estimator = bm.default_live_estimator()
    out = {}
    for g, fr in list(sorted(best.items()))[:max_n]:
        prepared = prepare_image(open(fr["path"], "rb").read())
        image = rd.decode(prepared)
        res = analyze(prepared, "single", verifier=lambda _b: None)
        top = max(res["detections"], key=lambda d: d.get("confidence") or 0, default=None)
        mask = contour_mask((top or {}).get("segmentation") or {}, image.shape[1], image.shape[0]) if top else None
        if mask is None:
            out[g] = {"status": "NOT_APPLICABLE", "reason": "no_chicken_mask"}
            continue
        crop = np.full_like(image, 128)
        crop[mask] = image[mask]                                              # chicken only: no litter, no marks
        x, y, w, h = cv2.boundingRect(mask.astype(np.uint8))
        ok, buf = cv2.imencode(".jpg", crop[y:y + h, x:x + w])
        prompt = bm.build_prompt("primary_vision_baseline", {})
        bm.assert_prompt_leak_free(prompt, float(fr["actual_kg"]))             # label/scale never in the request
        try:
            out[g] = estimator("primary_vision_baseline", prompt, buf.tobytes())
        except Exception as exc:  # noqa: BLE001
            out[g] = {"status": "UNAVAILABLE", "reason": type(exc).__name__}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--live", action="store_true", help="also run the Gemini/OpenRouter photo-only baseline (uses provider quota)")
    ap.add_argument("--max-live", type=int, default=45)
    args = ap.parse_args(argv)
    base = args.base
    manifest = {r["group_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_video_manifest.csv"))
                if r["training_eligibility"] == "ELIGIBLE"}
    idx = {r["frame_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_frames_index.csv"))}
    frames = [{**idx[f["frame_id"]], **f} for f in ev.read(os.path.join(base, "features", "kaggle_features.csv")) if f["frame_id"] in idx]
    feats = sorted({f for fs, _ in EXTRA.values() for f in fs})
    rows = ev.aggregate([f for f in frames if ev.frame_status(f, True)[0]], feats, "median")
    report = {"status": "EXPLORATORY_POST_HOC", "note": __doc__.split("\n\n")[1].strip(), "n_labelled_chickens": len(manifest),
              "experiments": {n: ev.evaluate(rows, fs, m, args.seed, len(manifest)) for n, (fs, m) in EXTRA.items()},
              "not_applicable": NOT_APPLICABLE}
    # like-for-like: the declared six + extras on ONLY the chickens every depth-based model could score
    all_feats = sorted({f for fs, _ in {**ev.CONFIGS, **EXTRA}.values() for f in fs})
    full_rows = ev.aggregate([f for f in frames if ev.frame_status(f, True)[0]], all_feats, "median")
    common = [r for r in full_rows if all(r.get(f) for f in all_feats)]
    report["like_for_like_common_chickens"] = {
        "n_chickens": len(common), "chickens": [r["id"] for r in common],
        "note": "Same chickens for every model, so coverage differences cannot flatter a model.",
        "results": {n: ev.evaluate(common, fs, m, args.seed, len(manifest))
                    for n, (fs, m) in {**ev.CONFIGS, **EXTRA}.items()}}
    # reference: declared baselines on the SAME chickens/frames, so the comparison is like for like
    report["reference_baselines"] = {n: ev.evaluate(rows, [], m, args.seed, len(manifest))
                                     for n, m in (("mean", "mean"), ("median", "median"))}
    if args.live:
        best = best_frames(frames)
        outcomes = live_photo_only(best, base, args.max_live, args.seed)
        ok = {g: o["kg"] for g, o in outcomes.items() if o["status"] == "OK"}
        entry = {"attempted": len(outcomes), "ok": len(ok),
                 "statuses": {s: sum(o["status"] == s for o in outcomes.values()) for s in {o["status"] for o in outcomes.values()}},
                 "coverage_of_labelled_chickens": len(ok) / len(manifest),
                 "reasons": sorted({o.get("reason") for o in outcomes.values() if o.get("reason")})}
        if len(ok) >= 3:
            act = np.array([float(manifest[g]["actual_kg"]) for g in ok]); pr = np.array([ok[g] for g in ok])
            ape = np.abs(pr - act) / act * 100
            entry.update(mae_kg=float(np.abs(pr - act).mean()), mape_pct=float(ape.mean()),
                         within_10pct=float((ape <= 10).mean() * 100), bias_kg=float((pr - act).mean()),
                         **ev.spread(act, pr, args.seed),
                         per_chicken=[{"group": g, "actual_kg": float(manifest[g]["actual_kg"]), "predicted_kg": ok[g]} for g in ok])
        report["gemini_photo_only_live"] = entry
    else:
        report["gemini_photo_only_live"] = {"status": "NOT_RUN", "reason": "pass --live to spend provider quota"}
    # downstream: how much does a given weight error move the research fat/oil estimate (slope x error)
    from services import fat_oil_training as T
    fat, oil = json.load(open(T.FAT_ARTIFACT)), json.load(open(T.OIL_ARTIFACT))
    fs_, os_ = fat["coefficients"]["live_weight_kg"], oil["coefficients"]["live_weight_kg"]
    sens = {}
    for k, v in {**{n: r for n, r in report["experiments"].items()}, **report["reference_baselines"]}.items():
        if v.get("mae_kg") is not None:
            sens[k] = {"mae_kg": v["mae_kg"], "fat_g_per_mae": round(fs_ * v["mae_kg"], 1),
                       "oil_g_per_mae": round(os_ * v["mae_kg"], 1), "oil_ml_per_mae": round(os_ * v["mae_kg"] / 0.91, 1)}
    report["downstream_fat_oil_sensitivity"] = {
        "label": "calculated from the fitted slopes x weight MAE; NOT measured fat/oil accuracy",
        "per_100g_weight_error": {"fat_g": round(fs_ * 0.1, 2), "oil_g": round(os_ * 0.1, 2), "oil_ml": round(os_ * 0.1 / 0.91, 2)},
        "by_candidate": sens, "chickens_with_oil_estimate_possible": sum(1.6 <= float(r["actual_kg"]) <= 2.5 for r in manifest.values()),
        "note": "Kaggle has no fat/oil labels, so it cannot improve the fat/oil regressions themselves; only the weight input."}
    path = os.path.join(base, "results", "kaggle_weight_extras.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("wrote", path)
    for n, r in report["experiments"].items():
        if "mape_pct" in r:
            print(f"  {n:30s} n={r['n_chickens_evaluated']:2d} MAE {r['mae_kg']:.3f}  MAPE {r['mape_pct']:5.1f}%  ±10%: {r['within_10pct']:3.0f}%")
    lc = report["like_for_like_common_chickens"]
    print(f"  like-for-like on {lc['n_chickens']} common chickens:")
    for n, r in lc["results"].items():
        if "mape_pct" in r:
            print(f"    {n:30s} MAE {r['mae_kg']:.3f}  MAPE {r['mape_pct']:5.1f}%  within10 {r['within_10pct']:3.0f}%  worst {r['max_ape_pct']:.0f}%")
    print("  live:", {k: v for k, v in report["gemini_photo_only_live"].items() if k != "per_chicken"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
