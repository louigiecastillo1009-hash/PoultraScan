"""Chicken-only silhouette (and optional relative-depth) features for the extracted Kaggle frames.

    python scripts/extract_kaggle_features.py [--depth] [--limit N] [--out datasets/chicken_weight]

Runs the PRODUCTION detector + instance segmentation (scan_cv.pipeline.analyze, no AI provider call) on every frame
exactly as a single-chicken scan would, so detector coverage and rejection reasons are measured, not assumed. Features
come from the chicken mask only and use the same definitions as scripts/extract_chicken_features.py (dimensionless
fractions of the frame; NOT centimetres - there is no calibration in this dataset). The label is never opened here.

Resumable and cached: a frame whose cache key (file sha256 + detector params) is unchanged is not reprocessed.
Output: features/kaggle_features.csv (one row per frame, including failures and their reason).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from scan_cv import depth as depth_mod  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.enrich import contour_mask  # noqa: E402
from scan_cv.pipeline import analyze  # noqa: E402
from services import research_dataset as rd  # noqa: E402
from services.research_regression import assert_no_leakage  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

FEATURES = ["mask_area_frac", "mask_long_frac", "mask_short_frac", "mask_aspect", "mask_solidity", "mask_box_fill",
            "depth_median", "depth_spread", "depth_std", "depth_separation", "depth_gradient"]
COLUMNS = ["frame_id", "cache_key", "image_w", "image_h", "detections", "multiple_detections", "framing", "segmentation",
           "detector_confidence", "touches_edge", "failure_reason", "depth_error", "extract_seconds"] + FEATURES


def cache_key(path: str, params, depth: bool) -> str:
    h = hashlib.sha256(open(path, "rb").read())
    h.update(json.dumps([getattr(params, "min_confidence", None), depth], default=str).encode())
    return h.hexdigest()[:20]


def extract(path: str, params, depth: bool) -> dict:
    t0 = time.time()
    prepared = prepare_image(open(path, "rb").read())
    image = rd.decode(prepared)
    h, w = image.shape[:2]
    res = analyze(prepared, "single", params=params, verifier=lambda _b: None)       # no AI call
    top = max(res["detections"], key=lambda d: d.get("confidence") or 0, default=None)
    row = {"image_w": w, "image_h": h, "detections": res["total_detected"], "multiple_detections": res["total_detected"] > 1,
           "framing": top["validation_status"] if top else "NO_DETECTION",
           "detector_confidence": round(top["confidence"], 3) if top and top.get("confidence") else ""}
    seg = (top or {}).get("segmentation") or {}
    if not top:
        row.update(segmentation="none", failure_reason="no_chicken_detected")
    elif not seg.get("reliable"):
        row.update(segmentation="unreliable", failure_reason="segmentation_unreliable")
    else:
        row.update(segmentation="reliable", failure_reason="", touches_edge=",".join(seg.get("touches_edge") or []),
                   mask_area_frac=seg["mask_area_fraction"], mask_long_frac=seg["oriented_length_px"] / max(h, w),
                   mask_short_frac=seg["oriented_width_px"] / max(h, w), mask_aspect=seg["length_to_width"],
                   mask_solidity=seg["solidity"],
                   mask_box_fill=seg["mask_area_px"] / (seg["oriented_length_px"] * seg["oriented_width_px"]))
        if depth:
            mask = contour_mask(seg, w, h)
            if mask is not None:
                try:
                    f = depth_mod.depth_features(depth_mod.depth_map(image), mask)
                    if f.get("available"):
                        row.update(depth_median=f["median_relative_depth"], depth_spread=f["relative_depth_spread"],
                                   depth_std=f["relative_depth_std"], depth_separation=f["foreground_background_separation"],
                                   depth_gradient=f["mean_gradient"])
                except Exception as exc:  # noqa: BLE001
                    row["depth_error"] = type(exc).__name__
    row["extract_seconds"] = round(time.time() - t0, 2)
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--depth", action="store_true", help="also relative-depth features (local ONNX model; slower)")
    ap.add_argument("--limit", type=int, default=None, help="process at most N uncached frames this run")
    args = ap.parse_args(argv)
    assert_no_leakage(FEATURES)
    index = os.path.join(args.out, "manifests", "kaggle_frames_index.csv")
    out = os.path.join(args.out, "features", "kaggle_features.csv")
    if not os.path.exists(index):
        print("run scripts/extract_video_frames.py first", file=sys.stderr)
        return 2
    cached = {}
    if os.path.exists(out):
        with open(out, newline="", encoding="utf-8") as fh:
            cached = {r["frame_id"]: r for r in csv.DictReader(fh)}
    params = load_params()
    frames = list(csv.DictReader(open(index, newline="", encoding="utf-8")))
    rows, fresh = [], 0
    try:
        for fr in frames:
            key = cache_key(fr["path"], params, args.depth)
            old = cached.get(fr["frame_id"])
            if old and old.get("cache_key") == key:
                rows.append(old)
                continue
            if args.limit is not None and fresh >= args.limit:
                if old:
                    rows.append(old)
                continue
            row = {"frame_id": fr["frame_id"], "cache_key": key, **extract(fr["path"], params, args.depth)}
            rows.append(row)
            fresh += 1
            print(fr["frame_id"], row["segmentation"], row["framing"], row["extract_seconds"], flush=True)
    finally:                                                      # always keep progress, even if interrupted
        if args.depth:
            depth_mod.release()
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
            wr.writeheader()
            wr.writerows(rows)
    print(f"{len(rows)} rows ({fresh} newly processed) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
