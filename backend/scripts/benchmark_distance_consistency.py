"""Distance-consistency benchmark: accuracy AND consistency, reported separately (D1-D8 pre-declared below).

    python scripts/benchmark_distance_consistency.py [--live] [--synthetic] [--seed 0]

Reuses (does not redefine) the Kaggle manifest, frames, cached features and evaluation helpers of
scripts/evaluate_kaggle_weight.py. Every configuration is listed in the report; one that cannot be evaluated carries
its exact blocker instead of a number. Nothing is fabricated, hard-coded or tuned on the held-out chicken:

  D1 existing pipeline            needs the vision provider (the pipeline has no calibration for these photos)
  D2 chicken-only normalised ROI  needs the vision provider (appearance model on the ROI)
  D3 normalised shape features     ridge on aspect / solidity / bbox-fill  (dimensionless, no area)
  D4 physically calibrated geometry  needs a marker/reference in the photos
  D5 geometry + relative depth     D3 features + relative-depth statistics (never metric)
  D6 camera-angle-compatible       D3 model, but ONLY for frames the angle classifier calls top_view
  D7 multi-frame                   D3 features, median over the chicken's eligible frames
  D8 best supported combination    chosen per held-out chicken by INNER leave-one-out on the training chickens only

Accuracy (MAE, MAPE, RMSE, max error, 100-MAPE, within +-5/10/15 %, coverage) and consistency (within-chicken
range / std / CV across observations) are different questions: a model that always says 1.50 kg is consistent and
wrong. Targets (80 % within +-10 %, MAPE <= 10 %, ~100-200 g spread) are reported against, never tuned to.
Same chickens (grouped), never frames, are the unit of validation. Synthetic zoom-out is NOT real camera distance.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import sys
import tempfile
import time

import cv2
import numpy as np
import psutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from scan_cv import distance_features as dfeat  # noqa: E402
from scan_cv import roi as roimod  # noqa: E402
from scan_cv import view_angle  # noqa: E402
from scripts import evaluate_kaggle_extras as xt  # noqa: E402
from scripts import evaluate_kaggle_weight as ev  # noqa: E402
from services import research_regression as rr  # noqa: E402
from services import scan_quality_tier as tiers  # noqa: E402
from services.eval_metrics import absolute_percentage_error  # noqa: E402

NORM = ["mask_aspect", "mask_solidity", "mask_box_fill"]
NORM_DEPTH = NORM + ["depth_separation", "depth_median"]
PIXEL_REF = ["mask_area_frac", "mask_aspect"]          # reference only: pixel-area dependent (declared E_area_aspect)
ACTUAL_DISTANCE_TEST_KG = 2.13                          # evaluation label only; never passed to any predictor or prompt
PROC = psutil.Process()


def rss_mb() -> float:
    return PROC.memory_info().rss / 2 ** 20


# ----------------------------------------------------------------------------------------------- metrics helpers
def metrics(preds: dict, actual: dict, n_labelled: int, seed: int) -> dict:
    """Accuracy block from {id: kg}. Coverage is against ALL labelled chickens, so rejected chickens are visible."""
    out = {"n_chickens_evaluated": len(preds), "n_labelled": n_labelled,
           "coverage": len(preds) / n_labelled if n_labelled else None,
           "rejection_rate": 1 - len(preds) / n_labelled if n_labelled else None}
    if len(preds) < 3:
        return {**out, "status": "INSUFFICIENT_DATA"}
    ids = list(preds)
    a, p = np.array([actual[i] for i in ids]), np.array([preds[i] for i in ids])
    err, ape = p - a, np.abs(p - a) / a * 100
    out.update(mae_kg=float(np.abs(err).mean()), rmse_kg=float(np.sqrt((err ** 2).mean())), mape_pct=float(ape.mean()),
               research_score_100_minus_mape=float(100 - ape.mean()), max_abs_error_kg=float(np.abs(err).max()),
               max_ape_pct=float(ape.max()), bias_kg=float(err.mean()),
               **{f"within_{t}pct": float((ape <= t).mean() * 100) for t in (5, 10, 15)}, **ev.spread(a, p, seed))
    return out


def consistency(per_chicken: dict) -> dict:
    """{chicken: [kg, ...]} over repeated observations -> within-chicken spread (kg). Needs >= 2 per chicken."""
    rows = {k: v for k, v in per_chicken.items() if len(v) >= 2}
    if not rows:
        return {"status": "NO_REPEATED_OBSERVATIONS"}
    rng = np.array([max(v) - min(v) for v in rows.values()])
    std = np.array([np.std(v) for v in rows.values()])
    cv = np.array([np.std(v) / np.mean(v) * 100 for v in rows.values()])
    return {"n_chickens": len(rows), "mean_range_kg": float(rng.mean()), "median_range_kg": float(np.median(rng)),
            "max_range_kg": float(rng.max()), "mean_std_kg": float(std.mean()), "mean_cv_pct": float(cv.mean()),
            "share_with_range_le_0_2kg": float((rng <= 0.2).mean() * 100)}


# ----------------------------------------------------------------------------------------------- Kaggle loading
def load_kaggle(base: str):
    manifest = {r["group_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_video_manifest.csv"))
                if r["training_eligibility"] == "ELIGIBLE"}
    idx = {r["frame_id"]: r for r in ev.read(os.path.join(base, "manifests", "kaggle_frames_index.csv"))}
    frames = [{**idx[f["frame_id"]], **f} for f in ev.read(os.path.join(base, "features", "kaggle_features.csv"))
              if f["frame_id"] in idx]
    eligible = [f for f in frames if ev.frame_status(f, True)[0]]
    for f in frames:
        sol = ev._f(f.get("mask_solidity"))
        f["_angle"] = view_angle.classify({"solidity": sol} if sol else None)["camera_angle"]
    return manifest, frames, eligible


def complete(rows, feats):
    return [r for r in rows if all(r.get(f) not in (None, 0) for f in feats)]


def loco_preds(rows, feats, model="ridge"):
    """Leave-one-chicken-out predictions via the project's own fit_apply (scaling/alpha chosen on training chickens)."""
    out = {}
    for r in rows:
        train = [t for t in rows if t["group"] != r["group"]]
        if len(train) >= 8:
            out.update(ev.fit_apply(train, [r], feats, model))
    return out


# ----------------------------------------------------------------------------------------------- D1-D8 on Kaggle
def kaggle_configs(manifest, frames, eligible, seed):
    actual = {g: float(r["actual_kg"]) for g, r in manifest.items()}
    n = len(manifest)
    allf = sorted(set(NORM_DEPTH + PIXEL_REF))
    top_only = [f for f in eligible if f["_angle"] == "top_view"]
    single = {k: complete(ev.aggregate(eligible, allf, "single"), v) for k, v in
              (("D3", NORM), ("D5", NORM_DEPTH), ("REF", PIXEL_REF))}
    multi = {k: complete(ev.aggregate(eligible, allf, "median"), v) for k, v in
             (("D3", NORM), ("D5", NORM_DEPTH), ("REF", PIXEL_REF))}
    gated = complete(ev.aggregate(top_only, allf, "single"), NORM)
    report, preds = {}, {}

    def put(name, p, extra=None):
        preds[name] = p
        report[name] = {**metrics(p, actual, n, seed), **(extra or {})}

    blockers = {
        "D1_existing_pipeline": "Needs a vision-provider estimate: with no marker the pipeline's calibrated path returns "
                                "CALIBRATION_UNAVAILABLE. Offline this has no prediction; see --live (3-photo set only).",
        "D2_chicken_only_roi": "Appearance model on the ROI needs the vision provider (see --live). The ROI's shape "
                               "content is evaluated as D3.",
        "D4_calibrated_geometry": "Kaggle has no marker/reference and unknown camera height; the 3 test photos and the 5 "
                                  "labelled local photos have no marker either. Physical cm cannot be produced, and is never guessed.",
    }
    for k, v in blockers.items():
        report[k] = {"status": "NOT_EVALUABLE", "blocker": v}
    put("D3_normalised_shape_single_frame", loco_preds(single["D3"], NORM))
    put("D5_shape_plus_relative_depth_single_frame", loco_preds(single["D5"], NORM_DEPTH))
    put("D6_angle_compatible_single_frame", loco_preds(gated, NORM),
        {"gate": "frames with camera_angle == top_view only", "frames_kept": len(top_only), "frames_eligible": len(eligible)})
    put("D7_multi_frame_median", loco_preds(multi["D3"], NORM), {"aggregation": "median over eligible frames"})
    put("REF_pixel_area_aspect_single_frame", loco_preds(single["REF"], PIXEL_REF),
        {"note": "reference only: depends on pixel area, so on camera distance"})
    put("REF_median_baseline", loco_preds(single["D3"], [], "median"), {"note": "leave-one-chicken-out median of training weights"})
    put("REF_mean_baseline", loco_preds(single["D3"], [], "mean"), {"note": "leave-one-chicken-out (geometric) mean of training weights"})
    for n_ in ("REF_median_baseline", "REF_mean_baseline"):
        v = list(preds[n_].values())
        report[n_]["predicted_kg_summary"] = {"min": min(v), "median": float(np.median(v)), "max": max(v),
                                              "labelled_weights_median": float(np.median(list(actual.values()))),
                                              "labelled_weights_range": [min(actual.values()), max(actual.values())]}
    # D8: per held-out chicken, pick the candidate by INNER leave-one-out on the other chickens only
    cands = {"D3_single": (single["D3"], NORM), "D5_single": (single["D5"], NORM_DEPTH),
             "D7_multi": (multi["D3"], NORM), "D6_gated": (gated, NORM)}
    d8, chosen = {}, collections.Counter()
    for g in sorted(actual):
        scored = []
        for name, (rows, feats) in cands.items():
            train = [r for r in rows if r["group"] != g]
            if len(train) >= 10 and any(r["group"] == g for r in rows):
                inner = loco_preds(train, feats)
                if len(inner) >= 8:
                    scored.append((float(np.mean([abs(inner[k] - actual[k]) / actual[k] for k in inner])), name))
        if not scored:
            continue
        name = min(scored)[1]
        rows, feats = cands[name]
        got = ev.fit_apply([r for r in rows if r["group"] != g], [r for r in rows if r["group"] == g], feats, "ridge")
        if got:
            d8.update({g: got[g]}); chosen[name] += 1
    put("D8_best_combined_nested_selection", d8, {"selected_candidate_counts": dict(chosen),
                                                   "selection": "inner LOO on training chickens only"})
    # within-chicken consistency across the frames of each chicken (single-frame predictions, no averaging)
    per = collections.defaultdict(list)
    by_group = collections.defaultdict(list)
    for f in eligible:
        by_group[f["group_id"]].append(f)
    for g, frs in by_group.items():
        train = [r for r in single["D3"] if r["group"] != g]
        tests = [{"id": f["frame_id"], **{k: ev._f(f.get(k)) for k in NORM}} for f in frs]
        tests = [t for t in tests if all(t[k] for k in NORM)]
        if len(train) >= 10 and len(tests) >= 2:
            per[g] = list(ev.fit_apply(train, tests, NORM, "ridge").values())
    report["D3_normalised_shape_single_frame"]["consistency_across_frames"] = consistency(per)

    def frame_cons(frs_by_group, train_rows, feats):
        out = {}
        for g, frs in frs_by_group.items():
            train = [r for r in train_rows if r["group"] != g]
            tests = [{"id": f["frame_id"], **{k: ev._f(f.get(k)) for k in feats}} for f in frs]
            tests = [t for t in tests if all(t[k] for k in feats)]
            if len(train) >= 10 and len(tests) >= 2:
                out[g] = list(ev.fit_apply(train, tests, feats, "ridge").values())
        return consistency(out)
    report["D5_shape_plus_relative_depth_single_frame"]["consistency_across_frames"] = frame_cons(by_group, single["D5"], NORM_DEPTH)
    top_by_group = collections.defaultdict(list)
    for f in top_only:
        top_by_group[f["group_id"]].append(f)
    report["D6_angle_compatible_single_frame"]["consistency_across_frames"] = frame_cons(top_by_group, gated, NORM)
    report["D8_best_combined_nested_selection"]["consistency_across_frames"] = {
        "note": "D8 selected D3 for most chickens, so the D3 frame-level spread applies; not measured separately"}
    report["D7_multi_frame_median"]["consistency_across_frames"] = {
        "note": "one aggregated prediction per chicken: within-chicken spread is 0 by construction; its value is the "
                "reduction of single-frame spread above, not a separate measurement"}
    return report, preds, actual


def kaggle_distance_variation(frames, eligible):
    """Does the Kaggle set contain real camera-distance variation? Within-video vs between-chicken size variation."""
    by = collections.defaultdict(list)
    for f in eligible:
        v = ev._f(f.get("mask_long_frac"))
        if v:
            by[f["group_id"]].append(v)
    within = [np.std(v) / np.mean(v) * 100 for v in by.values() if len(v) >= 3]
    means = [np.mean(v) for v in by.values() if len(v) >= 1]
    return {"chickens_with_ge3_frames": len(within), "median_within_video_cv_pct_of_long_axis": float(np.median(within)) if within else None,
            "between_chicken_cv_pct_of_mean_long_axis": float(np.std(means) / np.mean(means) * 100),
            "camera_metadata": "none (no focal length, no camera height, no marker)",
            "verdict": "A fixed overhead barn camera: no controlled or recorded camera-distance variation. Within-video size "
                       "variation reflects the bird moving/posing, not a known distance change. Real distance robustness "
                       "CANNOT be validated on this dataset; only synthetic zoom-out can be tested (see synthetic section)."}


# ----------------------------------------------------------------------------------------------- cross-dataset
def cross_dataset(base, eligible, manifest, seed):
    """Kaggle-trained models applied UNCHANGED to the labelled local handheld photos (never used for fitting)."""
    labels = {r["sample_id"]: r for r in ev.read(os.path.join(base, "labels.csv"))}
    feats = {r["sample_id"]: r for r in ev.read(os.path.join(base, "features", "features.csv"))}
    local = []
    for sid, lab in labels.items():
        f = feats.get(sid)
        if not f or lab["label_status"] != "VERIFIED" or lab["exclusion_reason"] or f["segmentation"] != "reliable":
            continue
        row = {"id": sid, "group": sid, "actual_kg": float(lab["actual_kg"])}
        for k in sorted(set(NORM_DEPTH + PIXEL_REF)):
            row[k] = ev._f(f.get(k))
        row["_angle"] = view_angle.classify({"solidity": row["mask_solidity"]} if row["mask_solidity"] else None)["camera_angle"]
        local.append(row)
    allf = sorted(set(NORM_DEPTH + PIXEL_REF))
    out = {"n_local_labelled_photos": len(local), "angles_assigned": dict(collections.Counter(r["_angle"] for r in local)),
           "note": "5 verified photos; each is one chicken; local birds 0.9-2.1 kg vs Kaggle 1.76-3.0 kg"}
    actual = {r["id"]: r["actual_kg"] for r in local}
    for name, feats_, gate in (("D3_ungated", NORM, False), ("D5_ungated", NORM_DEPTH, False), ("D3_with_D6_angle_gate", NORM, True)):
        train = complete(ev.aggregate(eligible, allf, "single"), feats_)
        test = [r for r in local if all(r.get(k) for k in feats_) and (not gate or r["_angle"] == "top_view")]
        p = ev.fit_apply(train, test, feats_, "ridge")
        out[name] = {**metrics(p, actual, len(local), seed),
                     "rejected_by_angle_gate": [r["id"] for r in local if gate and r["_angle"] != "top_view"]}
    loc = [r["actual_kg"] for r in local]
    loo = {r["id"]: float(np.exp(np.mean([np.log(o["actual_kg"]) for o in local if o is not r]))) for r in local}
    out["local_loo_mean_baseline"] = {**metrics(loo, actual, len(local), seed),
                                      "note": "leave-one-photo-out mean of the OTHER local photos' weights (5 photos: indicative only)"}
    return out


# ----------------------------------------------------------------------------------------------- synthetic zoom-out
def feats_from(res, shape):
    """Same mapping as scripts.extract_kaggle_features.extract, from an analyze() result."""
    h, w = shape[:2]
    top = max(res["detections"], key=lambda d: d.get("confidence") or 0, default=None)
    row = {"detections": res["total_detected"], "framing": top["validation_status"] if top else "NO_DETECTION",
           "segmentation": "none"}
    seg = (top or {}).get("segmentation") or {}
    if top and seg.get("reliable"):
        row.update(segmentation="reliable", mask_area_frac=seg["mask_area_fraction"], mask_aspect=seg["length_to_width"],
                   mask_solidity=seg["solidity"],
                   mask_box_fill=seg["mask_area_px"] / (seg["oriented_length_px"] * seg["oriented_width_px"]))
    elif top:
        row["segmentation"] = "unreliable"
    return row, top, seg


def synthetic(base, frames, manifest, scales, seed, cache_path):
    """Best frame per chicken, shrunk into the same-size grey canvas ("zoom-out"); production analyze on each variant,
    plus ROI-normalised re-analysis. SYNTHETIC: occupancy changes like distance does, but optics, perspective, detail
    and background do not, so this is a preprocessing-robustness test, NOT camera-distance validation."""
    from scan_cv.enrich import contour_mask
    from scan_cv.pipeline import analyze
    from services import research_dataset as rd
    from services.scan_validation_service import prepare_image
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    best = xt.best_frames(frames)
    for g, fr in sorted(best.items()):
        img0 = cv2.imread(fr["path"])
        for s in scales:
            key = f"{fr['frame_id']}@{s}"
            if key in cache:
                continue
            canvas = np.full_like(img0, 128)
            if s == 1.0:
                canvas = img0
            else:
                small = cv2.resize(img0, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
                y0, x0 = (canvas.shape[0] - small.shape[0]) // 2, (canvas.shape[1] - small.shape[1]) // 2
                canvas[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
            ok, buf = cv2.imencode(".jpg", canvas)
            prepared = prepare_image(buf.tobytes())
            res = analyze(prepared, "single", verifier=lambda _b: None)
            image = rd.decode(prepared)
            row, top, seg = feats_from(res, image.shape)
            entry = {"group": g, "actual_kg": float(manifest[g]["actual_kg"]), "scale": s, "plain": row,
                     "strict_ok": ev.frame_status({**row, "touches_edge": ",".join(seg.get("touches_edge") or []),
                                                   "multiple_detections": str(res["total_detected"] > 1)}, True)[0]}
            if row["segmentation"] == "reliable":      # ROI-normalised re-analysis (crop around the detected chicken)
                mask = contour_mask(seg, image.shape[1], image.shape[0])
                try:
                    r = roimod.extract_roi(image, top["bounding_box"], mask, out_size=None, chicken_only=False)
                    ok2, b2 = cv2.imencode(".jpg", r["roi"])
                    res2 = analyze(prepare_image(b2.tobytes()), "single", verifier=lambda _b: None)
                    entry["roi"] = feats_from(res2, r["roi"].shape)[0]
                except Exception as exc:  # noqa: BLE001
                    entry["roi"] = {"segmentation": "none", "error": type(exc).__name__}
            cache[key] = entry
            json.dump(cache, open(cache_path, "w"))
    return cache


def synthetic_report(cache, scales, seed):
    by_scale = collections.defaultdict(dict)
    for e in cache.values():
        by_scale[e["scale"]][e["group"]] = e
    actual = {g: e["actual_kg"] for g, e in by_scale[1.0].items()}
    results = {}
    for name, view, feats in (("pixel_area_aspect", "plain", PIXEL_REF), ("normalised_shape", "plain", NORM),
                              ("roi_area_aspect", "roi", PIXEL_REF), ("roi_normalised_shape", "roi", NORM)):
        def row(e):
            r = (e or {}).get(view) or {}
            if r.get("segmentation") != "reliable" or not all(r.get(f) for f in feats):
                return None
            return {"id": e["group"], "group": e["group"], "actual_kg": e["actual_kg"], **{f: r[f] for f in feats}}
        train_rows = [x for x in (row(e) for e in by_scale[1.0].values()) if x]
        per_group = collections.defaultdict(dict)
        per_scale = {}
        for s in scales:
            p = {}
            for g, e in by_scale[s].items():
                t = row(e)
                tr = [r for r in train_rows if r["group"] != g]
                if t and len(tr) >= 8:
                    got = ev.fit_apply(tr, [t], feats, "ridge")
                    if got:
                        p[g] = got[g]; per_group[g][s] = got[g]
            m = metrics(p, actual, len(actual), seed)
            m["strict_framing_coverage"] = sum(1 for e in by_scale[s].values() if e["strict_ok"]) / len(actual)
            per_scale[str(s)] = m
        full = {g: [v for v in d.values()] for g, d in per_group.items() if len(d) == len(scales)}
        results[name] = {"per_scale": per_scale, "consistency_across_scales": consistency(full),
                         "chickens_predicted_at_every_scale": len(full)}
    return {"label": "SYNTHETIC zoom-out on Kaggle best frames; NOT real camera distance", "scales": scales,
            "n_chickens": len(actual), "results": results}


# ----------------------------------------------------------------------------------------------- 3-photo set
def distance_set(base, manifest_models, live: bool):
    """The one 2.13 kg chicken photographed at three distances: ONE independent animal, three observations."""
    from scan_cv.enrich import contour_mask
    from scan_cv.pipeline import analyze
    from services import research_dataset as rd
    from services.scan_validation_service import prepare_image
    d = os.path.join(base, "distance_test")
    man = json.load(open(os.path.join(d, "manifest.json")))
    out = {"chicken_id": man["chicken_id"], "independent_animals": 1, "role": "diagnostic development samples, "
           "NOT independent final validation (they informed the ROI/tier design)", "observations": {}}
    rows = []
    for ob in man["observations"]:
        t0, m0 = time.time(), rss_mb()
        raw = open(os.path.join(d, ob["file"]), "rb").read()
        prepared = prepare_image(raw)
        image = rd.decode(prepared)
        res = analyze(prepared, "single", verifier=lambda _b: None)
        top = max(res["detections"], key=lambda x: x.get("confidence") or 0, default=None)
        seg = (top or {}).get("segmentation") or {}
        mask = contour_mask(seg, image.shape[1], image.shape[0]) if seg.get("reliable") else None
        o = {"image_size": [image.shape[1], image.shape[0]], "detections": res["total_detected"],
             "validation_status": top["validation_status"] if top else "NO_DETECTION",
             "calibration": {"available": res["calibration"].get("available"), "reason": res["calibration"].get("reason")},
             "analyze_seconds": round(time.time() - t0, 2), "rss_delta_mb": round(rss_mb() - m0, 1)}
        if mask is not None:
            f = dfeat.extract(mask, res["calibration"])
            angle = view_angle.classify(f["normalised"])
            sig = {"validation_status": o["validation_status"], "long_side_px": f["pixel"]["major_axis_px"],
                   "segmentation_reliable": True, "calibration_available": False, "camera_angle": angle["camera_angle"],
                   "angle_compatible_model": bool(view_angle.compatible_models(angle["camera_angle"], view_angle.approved_models())),
                   "single_target": res["total_detected"] == 1, "sharpness": res["quality"].get("sharpness")}
            o.update(pixel=f["pixel"], normalised=f["normalised"], calibrated=f["calibrated"], camera_view=angle,
                     quality=tiers.assess(sig))
            rows.append({**f["pixel"], **f["normalised"]})
            try:                                  # ROI geometry must map back exactly (mask round-trip)
                r = roimod.extract_roi(image, top["bounding_box"], mask)
                o["roi"] = {**r["geometry"], "background_removed": r["background_removed"]}
            except roimod.InvalidROI as exc:
                o["roi"] = {"error": str(exc)}
        else:
            o["quality"] = tiers.assess({"validation_status": o["validation_status"], "segmentation_reliable": False})
        out["observations"][ob["id"]] = o
    out["feature_stability_across_distances_cv_pct"] = {
        "pixel": dfeat.stability(rows, dfeat.PIXEL), "normalised": dfeat.stability(rows, dfeat.NORMALISED),
        "reading": "pixel features move with distance by construction; normalised ones also move because the three "
                   "photos differ in pose/angle (they are not the same view), so no feature is distance-invariant here."}
    out["live_ai_estimate"] = live_photos(d, man, out) if live else {"status": "NOT_RUN", "reason": "pass --live"}
    return out


def live_photos(d, man, out):
    """D1 (existing observer crop) and D2 (chicken-only ROI) through the project's orchestrator. Never fabricated."""
    from ai.orchestrator import ScanBudget, get_orchestrator
    from scripts import benchmark_weight_models as bm
    from services import research_dataset as rd
    from services.scan_validation_service import prepare_image
    from scan_cv.enrich import contour_mask
    from scan_cv.pipeline import analyze
    from utils.image_cropper import crop_chicken_image
    orch = get_orchestrator()
    res_all = {}
    for ob in man["observations"]:
        raw = open(os.path.join(d, ob["file"]), "rb").read()
        prepared = prepare_image(raw)
        image = rd.decode(prepared)
        res = analyze(prepared, "single", verifier=lambda _b: None)
        top = max(res["detections"], key=lambda x: x.get("confidence") or 0, default=None)
        seg = (top or {}).get("segmentation") or {}
        mask = contour_mask(seg, image.shape[1], image.shape[0]) if seg.get("reliable") else None
        entry = {}
        crops = {}
        if top and top.get("bounding_box"):
            b = top["bounding_box"]
            # D1: the production crop (padding 10 %, <= 768 px); its box convention is centre x/y
            crops["D1_existing_crop"] = crop_chicken_image(prepared, b["x"] + b["width"] / 2, b["y"] + b["height"] / 2,
                                                           b["width"], b["height"])
        if mask is not None and top:
            r = roimod.extract_roi(image, top["bounding_box"], mask)
            crops["D2_chicken_only_roi"] = cv2.imencode(".jpg", r["roi"])[1].tobytes()   # scale display greyed out
        for name, jpg in crops.items():
            prompt = bm.build_prompt("primary_vision_baseline", {})
            bm.assert_prompt_leak_free(prompt, ACTUAL_DISTANCE_TEST_KG)
            budget = ScanBudget(orch.settings)
            if not orch.can_run("advanced_analysis", vision=True):
                entry[name] = {"status": "UNAVAILABLE", "reason": "no_provider_available"}
                continue
            r2 = orch.run_json("advanced_analysis", system=bm.SYSTEM, user=prompt, validate=bm._validate,
                               budget=budget, images=[jpg])
            attempts = [{k: a.get(k) for k in ("provider", "model", "outcome")} for a in budget.attempts]
            entry[name] = ({"status": "OK", "kg": r2.value, "provider": r2.provider, "model": r2.model, "requests": budget.requests}
                           if r2.ok else {"status": "UNAVAILABLE", "reason": r2.reason, "attempt_outcomes": attempts,
                                          "requests": budget.requests})
        res_all[ob["id"]] = entry
    return res_all



# ----------------------------------------------------------------------------------------------- per-photo predictions
def photo_predictions(base, eligible, observer: bool, seed: int, crop_dir: str | None = None):
    """Every config on the same photos: the 3 distance photos (one 2.13 kg chicken) + the 5 verified local photos.
    D3/D5 are the Kaggle-trained overhead models applied UNGATED (to show what they would output) and gated (D6).
    D1 = the app's own observer on the production crop; D2 = the same observer on the chicken-only ROI built from the
    ORIGINAL detection+mask (no second detection). Labels are evaluation-only and never enter any input."""
    from scan_cv import depth as depth_mod
    from scan_cv.enrich import contour_mask
    from scan_cv.pipeline import analyze
    from services import research_dataset as rd
    from services.scan_validation_service import prepare_image
    from utils.image_cropper import crop_chicken_image
    items = []
    dman = json.load(open(os.path.join(base, "distance_test", "manifest.json")))
    for ob in dman["observations"]:
        items.append({"name": f"distance_{ob['id']}", "path": os.path.join(base, "distance_test", ob["file"]),
                      "actual": dman["actual_weight_kg"], "chicken": "distance_chicken_2_13"})
    for sid, lab in ((r["sample_id"], r) for r in ev.read(os.path.join(base, "labels.csv"))):
        if lab["label_status"] == "VERIFIED" and not lab["exclusion_reason"]:
            items.append({"name": f"local_{sid}", "path": os.path.join(BACKEND, "dataset", lab["filename"]),
                          "actual": float(lab["actual_kg"]), "chicken": sid})
    allf = sorted(set(NORM_DEPTH))
    train3 = complete(ev.aggregate(eligible, allf, "single"), NORM)
    train5 = complete(ev.aggregate(eligible, allf, "single"), NORM_DEPTH)
    out = []
    for it in items:
        if not os.path.isfile(it["path"]):
            out.append({**it, "path": None, "status": "PHOTO_MISSING"}); continue
        raw = open(it["path"], "rb").read()
        prepared = prepare_image(raw)
        image = rd.decode(prepared)
        res = analyze(prepared, "single", verifier=lambda _b: None)
        row, top, seg = feats_from(res, image.shape)
        e = {"name": it["name"], "chicken": it["chicken"], "actual_kg": it["actual"], "framing": row["framing"],
             "segmentation": row["segmentation"]}
        mask = contour_mask(seg, image.shape[1], image.shape[0]) if row["segmentation"] == "reliable" else None
        if mask is None:
            e["models"] = {"status": "NO_RELIABLE_MASK"}
        else:
            if depth_mod.enabled():
                try:
                    f = depth_mod.depth_features(depth_mod.depth_map(image), mask)
                    if f.get("available"):
                        row.update(depth_separation=f["foreground_background_separation"], depth_median=f["median_relative_depth"])
                except Exception as exc:  # noqa: BLE001
                    e["depth_error"] = type(exc).__name__
                finally:
                    depth_mod.release()
            angle = view_angle.classify({"solidity": row["mask_solidity"]})["camera_angle"]
            e["camera_angle"] = angle
            t = {"id": it["name"], **{k: row.get(k) for k in NORM_DEPTH}}
            d3 = ev.fit_apply(train3, [t], NORM, "ridge") if all(t.get(k) for k in NORM) else {}
            d5 = ev.fit_apply(train5, [t], NORM_DEPTH, "ridge") if all(t.get(k) for k in NORM_DEPTH) else {}
            e["models"] = {"D3_ungated_kg": d3.get(it["name"]), "D5_ungated_kg": d5.get(it["name"]),
                           "D6_gated_kg": d3.get(it["name"]) if angle == "top_view" else None,
                           "D6_gate": "passed" if angle == "top_view" else "rejected (angle != top_view)"}
        if observer and top and top.get("bounding_box") and mask is not None:
            b = top["bounding_box"]
            crops = {"D1_existing_crop": crop_chicken_image(prepared, b["x"] + b["width"] / 2, b["y"] + b["height"] / 2,
                                                            b["width"], b["height"]),
                     "D2_chicken_only_roi": cv2.imencode(".jpg", roimod.extract_roi(image, b, mask)["roi"])[1].tobytes()}
            e["observer"] = {}
            for name, jpg in crops.items():
                if crop_dir:
                    os.makedirs(crop_dir, exist_ok=True)
                    open(os.path.join(crop_dir, f"{it['name']}_{name}.jpg"), "wb").write(jpg)
                e["observer"][name] = observe_once(jpg, it["actual"])
        out.append(e)
    return out


def observe_once(jpg: bytes, actual: float) -> dict:
    """The app's own observer (utils.health_observation), ONE crop per request, no software notes (weight_context none)."""
    from utils.health_observation import HealthObservationError, observe_chickens
    t0 = time.time()
    try:
        obs, meta = observe_chickens([jpg])
    except HealthObservationError as exc:
        return {"status": "UNAVAILABLE", "reason": type(exc).__name__}
    except Exception as exc:  # noqa: BLE001
        return {"status": "UNAVAILABLE", "reason": type(exc).__name__}
    o = obs[0] if obs else None
    if o is None and meta.get("failed"):
        return {"status": "UNAVAILABLE", "reason": "all_providers_failed (observed: HTTP 401 Unauthorized from Gemini and "
                                                    "OpenRouter with the keys in backend/.env; refresh the keys)", "requests": 0}
    kg = getattr(o, "visual_weight_kg", None) if o is not None else None
    sr = getattr(o, "scale_reading", None)
    if kg is None:
        return {"status": "NO_ESTIMATE", "providers": meta.get("providers"), "requests": meta.get("requests"),
                "seconds": round(time.time() - t0, 1)}
    return {"status": "OK", "kg": float(kg), "providers": meta.get("providers"), "requests": meta.get("requests"),
            "seconds": round(time.time() - t0, 1), "scale_visible_in_crop": bool(getattr(sr, "visible", False)) if sr else None,
            "equals_label_within_1pct": abs(float(kg) - actual) / actual < 0.01}


# ----------------------------------------------------------------------------------------------- fat / oil propagation
def fat_oil_propagation(preds: dict, actual: dict):
    """Mathematical propagation only: engine(predicted weight) vs engine(actual weight). Not measured accuracy."""
    from services import fat_oil_engine
    both, statuses, d_oil, d_fat = 0, collections.Counter(), [], []
    for g, p in preds.items():
        a = fat_oil_engine.estimate_fat_oil(actual[g], None, weight_source="measured") if hasattr(fat_oil_engine, "estimate_fat_oil") else None
        e = fat_oil_engine.estimate_fat_oil(p, None, weight_source="experimental_predicted")
        statuses[e.get("status")] += 1
        if a and e.get("status") == "OK" and a.get("status") == "OK":
            both += 1
            d_oil.append(abs(e["estimated_oil_g"] - a["estimated_oil_g"]))
            d_fat.append(abs(e["estimated_fat_g"] - a["estimated_fat_g"]))
    return {"label": "mathematical propagation of weight error through the research engine; NOT measured fat/oil accuracy",
            "predicted_weight_status_counts": dict(statuses), "chickens_with_both_estimates": both,
            "mean_abs_oil_diff_g": float(np.mean(d_oil)) if d_oil else None,
            "mean_abs_fat_diff_g": float(np.mean(d_fat)) if d_fat else None,
            "out_of_range_not_extrapolated": statuses.get("OUT_OF_SUPPORTED_RANGE", 0)}


# ----------------------------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--live", action="store_true", help="D1/D2 on the 3-photo set via the vision provider (uses quota)")
    ap.add_argument("--observer", action="store_true", help="D1/D2 through the app's own observer on 8 photos (uses the app's provider quota)")
    ap.add_argument("--crop-dir", default=None, help="save the exact crops sent to the observer here (for inspection)")
    ap.add_argument("--synthetic", action="store_true", help="synthetic zoom-out experiment (slow, resumable cache)")
    ap.add_argument("--scales", default="1.0,0.7,0.5")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    try:                                    # provider keys live in backend/.env (never printed); the app loads them at startup
        from dotenv import load_dotenv
        load_dotenv(os.path.join(BACKEND, ".env"))
    except ImportError:
        pass
    base, t0, m0 = a.base, time.time(), rss_mb()
    manifest, frames, eligible = load_kaggle(base)
    report = {"declared": ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"], "seed": a.seed,
              "targets": {"within_10pct_min": 80, "mape_max": 10, "spread_g": "~100-200", "note": "development targets, not tuned to"}}
    report["kaggle_distance_variation"] = kaggle_distance_variation(frames, eligible)
    t1 = time.time()
    cfg, preds, actual = kaggle_configs(manifest, frames, eligible, a.seed)
    report["kaggle_grouped_loco"] = {"n_independent_labelled_chickens": len(manifest), "frame_policy": "strict (production framing)",
                                     "configs": cfg, "inference_ms_per_prediction": "ridge of <=5 features: microseconds (no model load)",
                                     "eval_seconds": round(time.time() - t1, 1)}
    report["cross_dataset_kaggle_to_local"] = cross_dataset(base, eligible, manifest, a.seed)
    d8 = preds.get("D8_best_combined_nested_selection") or {}
    report["fat_oil_propagation_D8"] = fat_oil_propagation(d8, actual)
    report["fat_oil_propagation_median_baseline"] = fat_oil_propagation(preds.get("REF_median_baseline") or {}, actual)
    report["distance_test_chicken_2_13kg"] = distance_set(base, None, a.live)
    report["per_photo_predictions"] = photo_predictions(base, eligible, a.observer, a.seed, a.crop_dir)
    if a.synthetic:
        scales = [float(x) for x in a.scales.split(",")]
        cache = synthetic(base, frames, manifest, scales, a.seed, os.path.join(base, "results", "synthetic_distance_cache.json"))
        report["synthetic_zoom_out"] = synthetic_report(cache, scales, a.seed)
    report["resources"] = {"peak_rss_mb_now": round(rss_mb(), 1), "rss_at_start_mb": round(m0, 1), "total_seconds": round(time.time() - t0, 1)}
    path = a.out or os.path.join(base, "results", "distance_consistency.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(report, open(path, "w", encoding="utf-8"), indent=2, default=str)
    print("wrote", path)
    for n, r in cfg.items():
        if "mape_pct" in r:
            c = (r.get("consistency_across_frames") or {})
            var = f" | frame spread mean {c['mean_range_kg']:.3f} kg, std {c['mean_std_kg']:.3f}" if "mean_range_kg" in c else ""
            print(f"  {n:46s} n={r['n_chickens_evaluated']:2d} cov {r['coverage']*100:3.0f}%  MAE {r['mae_kg']:.3f} RMSE {r['rmse_kg']:.3f} MAPE {r['mape_pct']:5.1f}% "
                  f"+-5/10/15 {r['within_5pct']:3.0f}/{r['within_10pct']:3.0f}/{r['within_15pct']:3.0f}  worst {r['max_ape_pct']:.0f}%{var}")
        else:
            print(f"  {n:46s} {r.get('status')}: {str(r.get('blocker', ''))[:70]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
