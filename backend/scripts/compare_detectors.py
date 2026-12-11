"""DEV-ONLY: compare the ONNX detector with the original PyTorch one on real images.

Usage (from backend/, needs torch + ultralytics): python scripts/compare_detectors.py [--limit N]
Prints per-run agreement: detection counts, matched boxes (IoU >= 0.5), mean IoU, confidence gap.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import torch_reference_detector as ref  # noqa: E402
from scan_cv import detector as onnx  # noqa: E402
from scan_cv.config import load_params  # noqa: E402


def iou(a, b):
    w = min(a["x2"], b["x2"]) - max(a["x1"], b["x1"])
    h = min(a["y2"], b["y2"]) - max(a["y1"], b["y1"])
    inter = max(0, w) * max(0, h)
    union = (a["x2"] - a["x1"]) * (a["y2"] - a["y1"]) + (b["x2"] - b["x1"]) * (b["y2"] - b["y1"]) - inter
    return inter / union if union > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dir", default=os.path.join(os.path.dirname(__file__), "..", "static", "debug_uploads"))
    args = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(args.dir, "*.jpg")) + glob.glob(os.path.join(args.dir, "*.png")))
    if args.limit:
        paths = paths[: args.limit]
    params = load_params()
    n_ref = n_onnx = matched = same_count = images = 0
    ious, gaps, misses = [], [], []
    for path in paths:
        image = cv2.imread(path)
        if image is None:
            continue
        images += 1
        a, b = ref.detect(image, params), onnx.detect(image, params)
        n_ref += len(a)
        n_onnx += len(b)
        same_count += len(a) == len(b)
        used = set()
        for box in a:
            best, best_i = 0.0, None
            for j, other in enumerate(b):
                if j not in used and iou(box, other) > best:
                    best, best_i = iou(box, other), j
            if best_i is not None and best >= 0.5:
                used.add(best_i)
                matched += 1
                ious.append(best)
                gaps.append(abs(box["confidence"] - b[best_i]["confidence"]))
        if len(a) != len(b):
            misses.append((os.path.basename(path), len(a), len(b)))
    print(f"images={images}  torch_boxes={n_ref}  onnx_boxes={n_onnx}  same_count_images={same_count}/{images}")
    print(f"matched(IoU>=0.5)={matched}/{n_ref} torch boxes; unmatched onnx extras={n_onnx - matched}")
    if ious:
        print(f"mean IoU of matches={np.mean(ious):.4f}  min={np.min(ious):.4f}  "
              f"mean |conf gap|={np.mean(gaps):.4f}  max={np.max(gaps):.4f}")
    for name, x, y in misses[:15]:
        print(f"  count differs: {name} torch={x} onnx={y}")


if __name__ == "__main__":
    main()
