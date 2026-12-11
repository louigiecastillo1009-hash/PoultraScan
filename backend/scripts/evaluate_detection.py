"""Measure chicken-count accuracy of the detector against labelled photos.

Labels: JSON list of {"file": <name in --images>, "chickens": <int>} (optionally "note"). Images
whose count cannot be established (very dense flocks, aerial views) can be marked
{"file": ..., "chickens": null, "note": ...}; they are reported but not scored.

Metrics are at the level of COUNTS per image (a detection is counted as correct only up to the
labelled number); box-level precision/IoU needs labelled boxes, which this file does not hold.
    precision = counted birds that exist / counted birds
    recall    = labelled birds that were counted / labelled birds
    count accuracy = images whose count is exactly right
    duplicates = detections beyond the labelled count in images where the count is exceeded
Also reports latency per image and peak process memory.

Usage (from backend/):
    python scripts/evaluate_detection.py scripts/detection_labels_sample.json --images static/debug_uploads
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402

from scan_cv.config import load_params  # noqa: E402
from scan_cv.detector import detect  # noqa: E402


def score(rows: list[dict]) -> dict:
    scored = [r for r in rows if r["labelled"] is not None]
    true_total = sum(r["labelled"] for r in scored)
    found = sum(min(r["detected"], r["labelled"]) for r in scored)
    detected_total = sum(r["detected"] for r in scored)
    extra = sum(max(0, r["detected"] - r["labelled"]) for r in scored)
    return {
        "images_scored": len(scored),
        "labelled_birds": true_total, "detected_boxes": detected_total,
        "matched_birds": found, "extra_boxes": extra,
        "precision": (found / detected_total) if detected_total else None,
        "recall": (found / true_total) if true_total else None,
        "false_negative_rate": ((true_total - found) / true_total) if true_total else None,
        "count_accuracy": (sum(r["detected"] == r["labelled"] for r in scored) / len(scored)) if scored else None,
        "images_with_extra_boxes": sum(r["detected"] > r["labelled"] for r in scored),
        "images_with_missed_birds": sum(r["detected"] < r["labelled"] for r in scored),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("labels")
    ap.add_argument("--images", required=True)
    args = ap.parse_args(argv)
    labels = json.load(open(args.labels, encoding="utf-8"))
    params = load_params()
    rows, times = [], []
    for item in labels:
        path = os.path.join(args.images, item["file"])
        image = cv2.imread(path)
        if image is None:
            print(f"missing image: {path}", file=sys.stderr)
            continue
        detect(image, params) if not times else None            # first call includes model load: discard
        started = time.perf_counter()
        boxes = detect(image, params)
        times.append((time.perf_counter() - started) * 1000)
        rows.append({"file": item["file"], "labelled": item["chickens"], "detected": len(boxes),
                     "note": item.get("note")})
    try:
        import psutil
        peak = psutil.Process().memory_info().rss / 1e6
    except Exception:  # noqa: BLE001
        peak = None
    result = {"per_image": rows, "summary": score(rows),
              "latency_ms": {"mean": sum(times) / len(times), "max": max(times)} if times else None,
              "process_rss_mb_at_end": peak,
              "caveat": "Counts only, small sample; labels are not an independent test set unless you supply one."}
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
