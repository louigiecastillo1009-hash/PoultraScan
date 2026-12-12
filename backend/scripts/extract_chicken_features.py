"""Branch B - chicken-only features for independent weight prediction (NO scale-display evidence, no labels).

    python scripts/extract_chicken_features.py [--out datasets/chicken_weight] [--depth]

Runs the production detector + instance segmentation on each photo exactly as a scan would, then derives features
from the CHICKEN MASK only. The label file is never opened here. Outputs:
  features/features.csv      one row per photo, feature columns + quality flags (names pass the leakage guard)
  processed/chicken_masks/   mask PNGs;  processed/chicken_crops/  chicken-only crops (background greyed out)
  processed/depth_maps/      relative depth (when --depth)

Feature groups:
  mask_*  scale-free silhouette features (size ones depend on camera distance: unknown here, so they are weak)
  depth_* relative depth inside the mask (optional; evaluated before use)
  ref_*   EXPERIMENTAL same-device reference: chicken size divided by the scale's LCD-field size. Only valid when the
          same scale model is visible; NOT available in an ordinary scale-free scan, so evaluated as a separate mode.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(BACKEND, ".env"))

from scan_cv import depth as depth_mod  # noqa: E402
from scan_cv import scale_region  # noqa: E402
from scan_cv.enrich import contour_mask  # noqa: E402
from scan_cv.pipeline import analyze  # noqa: E402
from services import research_dataset as rd  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

FEATURE_COLUMNS = ["mask_area_frac", "mask_long_frac", "mask_short_frac", "mask_aspect", "mask_solidity",
                   "mask_box_fill", "depth_median", "depth_spread", "depth_std", "depth_separation", "depth_gradient",
                   "ref_long", "ref_area"]


def mask_for(seg, w, h):
    return contour_mask(seg, w, h)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--raw", default=None)
    ap.add_argument("--min-confidence", type=float, default=None,
                    help="research-only detector floor (production uses 0.5); lowers miss rate, adds weak boxes")
    ap.add_argument("--depth", action="store_true", help="also extract relative-depth features (local ONNX model)")
    args = ap.parse_args(argv)
    from scripts.prepare_chicken_dataset import default_raw
    raw = args.raw or default_raw()
    manifest = json.load(open(os.path.join(args.out, "manifest.json"), encoding="utf-8"))
    rows = []
    for entry in rd.unique(manifest["samples"]):
        sid = entry["sample_id"]
        t0 = time.time()
        for sub, ext in (("chicken_masks", "png"), ("chicken_crops", "jpg"), ("depth_maps", "png")):   # no stale outputs
            stale = os.path.join(args.out, "processed", sub, f"{sid}.{ext}")
            if os.path.exists(stale):
                os.remove(stale)
        prepared = prepare_image(open(os.path.join(raw, entry["filename"]), "rb").read())
        image = rd.decode(prepared)
        h, w = image.shape[:2]
        import dataclasses
        from scan_cv.config import load_params
        params = load_params()
        if args.min_confidence is not None:
            params = dataclasses.replace(params, min_confidence=args.min_confidence)
        res = analyze(prepared, "single", params=params, verifier=lambda _b: None)   # no AI call
        top = max(res["detections"], key=lambda d: d.get("confidence") or 0, default=None)   # as a single scan would
        dets = [top] if top and (top.get("segmentation") or {}).get("reliable") else []
        row = {"sample_id": sid, "image_w": w, "image_h": h, "detections": res["total_detected"],
               "detector_valid": bool(top and top["valid"]),
               "framing": (top["validation_status"] if top else "NO_DETECTION"),
               "segmentation": "reliable" if dets else "unavailable_or_unreliable", "multiple_detections": res["total_detected"] > 1,
               "detector_confidence": round(top["confidence"], 3) if top and top.get("confidence") else None}
        if dets:
            d = max(dets, key=lambda x: x.get("confidence") or 0)
            seg = d["segmentation"]
            row.update(mask_area_frac=seg["mask_area_fraction"], mask_long_frac=seg["oriented_length_px"] / max(h, w),
                       mask_short_frac=seg["oriented_width_px"] / max(h, w), mask_aspect=seg["length_to_width"],
                       mask_solidity=seg["solidity"],
                       mask_box_fill=seg["mask_area_px"] / (seg["oriented_length_px"] * seg["oriented_width_px"]),
                       touches_edge=",".join(seg.get("touches_edge") or []))
            mask = mask_for(seg, w, h)
            if mask is not None:
                cv2.imwrite(os.path.join(args.out, "processed", "chicken_masks", f"{sid}.png"), mask.astype(np.uint8) * 255)
                crop = np.full_like(image, 128)
                crop[mask] = image[mask]                               # chicken only: scale, hands, background greyed out
                x, y, bw, bh = cv2.boundingRect(mask.astype(np.uint8))
                cv2.imwrite(os.path.join(args.out, "processed", "chicken_crops", f"{sid}.jpg"), crop[y:y + bh, x:x + bw])
                if args.depth:
                    try:
                        dmap = depth_mod.depth_map(image)
                        f = depth_mod.depth_features(dmap, mask)
                        if f.get("available"):
                            row.update(depth_median=f["median_relative_depth"], depth_spread=f["relative_depth_spread"],
                                       depth_std=f["relative_depth_std"], depth_separation=f["foreground_background_separation"],
                                       depth_gradient=f["mean_gradient"])
                        cv2.imwrite(os.path.join(args.out, "processed", "depth_maps", f"{sid}.png"), (dmap * 255).astype(np.uint8))
                    except Exception as exc:  # noqa: BLE001
                        row["depth_error"] = type(exc).__name__
                    finally:
                        depth_mod.release()
            region = scale_region.display_region(image)
            if region and region.get("field_long_side_px"):
                ruler = region["field_long_side_px"]
                row.update(ref_long=seg["oriented_length_px"] / ruler, ref_area=seg["mask_area_px"] / ruler ** 2)
        row["extract_seconds"] = round(time.time() - t0, 2)
        rows.append(row)
        print(sid, row["segmentation"], row["framing"], {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items() if k in FEATURE_COLUMNS})
    cols = ["sample_id", "image_w", "image_h", "detections", "detector_valid", "framing", "segmentation",
            "multiple_detections", "detector_confidence", "touches_edge", "depth_error", "extract_seconds"] + FEATURE_COLUMNS
    from services.research_regression import assert_no_leakage
    assert_no_leakage(FEATURE_COLUMNS)
    os.makedirs(os.path.join(args.out, "features"), exist_ok=True)
    with open(os.path.join(args.out, "features", "features.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
