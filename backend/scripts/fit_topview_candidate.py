"""Fit and PRESERVE the experimental top-view weight candidate from the Kaggle videos. It is never activated.

    python scripts/fit_topview_candidate.py [--config G_area_aspect_depth_ridge] [--out models/candidates]

The candidate is whichever of the six PRE-DECLARED configurations (scripts/evaluate_kaggle_weight.py) the caller names;
the default is the best declared one. The artifact records its supported conditions (top view, no calibration, Kaggle
weight range), its leave-one-chicken-out metrics, and the fact that it was never validated on handheld smartphone photos.
It is written under models/candidates/ with a schema that scan_cv.weight_model REJECTS, so copying it to
models/weight_model.json cannot activate it; use scripts/model_registry.py review for any future approval.
Refuses to overwrite an existing file.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from scripts import evaluate_kaggle_weight as ev  # noqa: E402
from services import fat_oil_training as T  # noqa: E402
from services import research_regression as rr  # noqa: E402


def build(base: str, config: str) -> dict:
    feats_needed, model = ev.CONFIGS[config]
    if not feats_needed or model != "ridge":
        raise SystemExit("only ridge feature configurations can be preserved as a candidate")
    manifest = {r["group_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_video_manifest.csv"))
                if r["training_eligibility"] == "ELIGIBLE"}
    idx = {r["frame_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_frames_index.csv"))}
    feat_path = os.path.join(base, "features", "kaggle_features.csv")
    frames = [{**idx[f["frame_id"]], **f} for f in ev.read(feat_path) if f["frame_id"] in idx]
    eligible = [f for f in frames if ev.frame_status(f, True)[0]]
    rows = [r for r in ev.aggregate(eligible, feats_needed, "median") if all(r.get(f) for f in feats_needed)]
    if len(rows) < 10:
        raise SystemExit(f"only {len(rows)} chickens: refusing to fit")
    validation = ev.evaluate(rows, feats_needed, model, 0, len(manifest))
    y = np.log(np.array([r["actual_kg"] for r in rows]))
    X = np.log(np.array([[r[f] for f in feats_needed] for r in rows]))
    Z, mean, std = rr._design(X)
    alpha = rr._inner_alpha(X, y, (0.1, 1.0, 10.0))
    coef = rr._fit_ridge(Z, y, alpha)
    kg = [r["actual_kg"] for r in rows]
    validation.pop("per_chicken", None)
    return {
        "artifact_kind": "experimental_topview_weight_candidate",   # NOT the weight_model.json schema: cannot be activated
        "model_id": f"topview-kaggle-{config}-{len(rows)}chickens", "version": "0.1.0-experimental",
        "approval_status": "experimental", "activated": False, "task": "estimate_live_weight_kg",
        "model_type": "log-log ridge regression on dimensionless silhouette features",
        "equation": "log(kg) = intercept + sum(coef_i * (log(feature_i) - mean_i) / std_i)",
        "features": feats_needed, "feature_units": "fractions of the frame / ratios (NOT centimetres)",
        "standardisation": {"mean_log": [float(v) for v in np.atleast_1d(mean)], "std_log": [float(v) for v in np.atleast_1d(std)]},
        "coefficients": [float(v) for v in np.atleast_1d(coef)[1:]] if len(np.atleast_1d(coef)) == len(feats_needed) + 1 else [float(v) for v in np.atleast_1d(coef)],
        "coefficient_layout": "see raw_coef: first element is the intercept when length == n_features + 1",
        "raw_coef": [float(v) for v in np.atleast_1d(coef)], "ridge_alpha": float(alpha),
        "supported_camera_angles": ["top_view"], "unsupported_camera_angles": ["side_view", "front_view", "oblique", "unknown"],
        "calibration_required": False, "calibration_available_in_training": False,
        "supported_weight_range_kg": [min(kg), max(kg)],
        "training": {"dataset": "kaggle-lucasheilbuthh-v2 (overhead barn videos, weights from filenames)",
                     "independent_chickens": len(rows), "labelled_chickens_total": len(manifest),
                     "frames_used": len(eligible), "frame_policy": "strict (framing READY, reliable mask, not touching edge, 1 detection)",
                     "aggregation": "median of eligible frames per chicken", "features_sha256": T.sha256(feat_path)},
        "validation": {"method": "leave-one-chicken-out on the same chickens", "metrics": validation,
                       "kaggle_to_local_photos": "FAILED (0% within +-10%): not valid for handheld side/oblique photos",
                       "independent_validation": "none"},
        "trained_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "known_limitations": [
            "Only 26-29 independent chickens; labels come from filenames and their measurement method is undocumented.",
            "Top-down views with unknown camera height: pixel fractions confound size with distance.",
            "Production-like framing validation rejects most overhead frames; coverage is partial.",
            "Selected as the best of six declared configurations on the same chickens it is scored on: optimistic.",
            "No top-view camera-angle classifier exists, so nothing can route a scan to this model."],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--config", default="G_area_aspect_depth_ridge", choices=sorted(ev.CONFIGS))
    ap.add_argument("--out", default=os.path.join(BACKEND, "models", "candidates"))
    args = ap.parse_args(argv)
    art = build(args.base, args.config)
    path = os.path.join(args.out, f"weight_candidate_{art['model_id']}.json")
    if os.path.exists(path):
        print(f"refusing to overwrite {path}", file=sys.stderr)
        return 3
    os.makedirs(args.out, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(art, fh, indent=2)
        fh.write("\n")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
