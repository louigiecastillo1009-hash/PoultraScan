"""DEV: draw the backend's detections on images, to tell backend errors from frontend rendering errors.

Usage (from backend/): python scripts/annotate_detections.py [--out DIR] [--limit N] [image ...]
Writes annotated copies plus a per-image summary (boxes, confidences, nested-box pairs).
Boxes are drawn from the same detect() output the API uses, in original-image pixels.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402

from scan_cv.config import load_params  # noqa: E402
from scan_cv.detector import detect  # noqa: E402


def inside_fraction(small, big):
    w = min(small["x2"], big["x2"]) - max(small["x1"], big["x1"])
    h = min(small["y2"], big["y2"]) - max(small["y1"], big["y1"])
    area = max(1e-9, (small["x2"] - small["x1"]) * (small["y2"] - small["y1"]))
    return max(0, w) * max(0, h) / area


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="*")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "..", ".bench", "annotated"))
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    paths = args.images or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "static", "debug_uploads", "*.jpg")))
    if args.limit:
        paths = paths[: args.limit]
    os.makedirs(args.out, exist_ok=True)
    params = load_params()
    for path in paths:
        image = cv2.imread(path)
        if image is None:
            continue
        boxes = detect(image, params)
        nested = [(i, j) for i, a in enumerate(boxes) for j, b in enumerate(boxes)
                  if i != j and a["confidence"] >= b["confidence"] and inside_fraction(b, a) > 0.85]
        for n, b in enumerate(boxes, 1):
            p1, p2 = (int(b["x1"]), int(b["y1"])), (int(b["x2"]), int(b["y2"]))
            cv2.rectangle(image, p1, p2, (0, 215, 255), max(2, image.shape[1] // 400))
            cv2.putText(image, f"#{n} {b['confidence']:.2f}", (p1[0], max(20, p1[1] - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, max(0.6, image.shape[1] / 1600), (0, 215, 255), 2)
        cv2.imwrite(os.path.join(args.out, os.path.basename(path)), image)
        print(f"{os.path.basename(path)}  {image.shape[1]}x{image.shape[0]}  boxes={len(boxes)}  "
              f"conf={[round(b['confidence'], 2) for b in boxes]}  nested_pairs={nested}")


if __name__ == "__main__":
    main()
