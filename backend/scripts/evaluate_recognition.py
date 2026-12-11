"""Measure chicken RECOGNITION (is there a chicken, and how many) against hand-labelled photos.

Labels: JSON {"<category>/<file>": {"chickens": <int or null>, "note": "..."}}. `chickens: 0` marks
a negative (no chicken, including other birds); null = present but not countable (not scored for
count). Labels are written by looking at each image (contact sheets), NOT taken from the search
query, and they are not an independent annotator's: say so when reporting results.

Reports, per category and overall, at the accepted-chicken level used by the app:
    image-level recall      = chicken photos where at least one chicken was found
    image-level false-pos   = non-chicken photos where something was reported as a chicken
    count accuracy          = photos whose count equals the label (scored photos only)
It also reports the verification stage reached, so the AI-verification workload is visible:
    local      -> decided by the on-device detector alone (no API request)
    ai_needed  -> would ask the vision model for a second opinion (counted, not called)

Usage (from backend/):
    python scripts/evaluate_recognition.py research_local/recognition_eval/labels.json \
        --images research_local/recognition_eval [--min-conf 0.5] [--sweep]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402

from scan_cv.config import load_params  # noqa: E402
from scan_cv.detector import detect  # noqa: E402


def run(images_dir: str, labels: dict, params) -> list[dict]:
    rows = []
    for key, label in sorted(labels.items()):
        path = os.path.join(images_dir, key)
        image = cv2.imread(path)
        if image is None:
            print(f"cannot read {key}", file=sys.stderr)
            continue
        started = time.perf_counter()
        boxes = detect(image, params)
        ms = (time.perf_counter() - started) * 1000
        confs = sorted((float(b["confidence"]) for b in boxes), reverse=True)
        rows.append({"file": key, "category": key.split("/")[0], "labelled": label["chickens"],
                     "detected": len(boxes), "top_conf": confs[0] if confs else 0.0, "confs": confs, "ms": ms})
    return rows


def summarise(rows: list[dict]) -> dict:
    pos = [r for r in rows if r["labelled"] != 0]
    neg = [r for r in rows if r["labelled"] == 0]
    found = [r for r in pos if r["detected"] > 0]
    false_pos = [r for r in neg if r["detected"] > 0]
    scored = [r for r in rows if r["labelled"] is not None]
    exact = [r for r in scored if r["detected"] == r["labelled"]]
    return {
        "images": len(rows), "chicken_photos": len(pos), "non_chicken_photos": len(neg),
        "image_recall": round(len(found) / len(pos), 3) if pos else None,
        "image_false_positive_rate": round(len(false_pos) / len(neg), 3) if neg else None,
        "count_accuracy": round(len(exact) / len(scored), 3) if scored else None,
        "missed": [r["file"] for r in pos if r["detected"] == 0],
        "false_positives": [(r["file"], round(r["top_conf"], 2)) for r in false_pos],
        "median_ms": round(sorted(r["ms"] for r in rows)[len(rows) // 2], 0) if rows else None,
    }


def by_category(rows: list[dict]) -> dict:
    groups = defaultdict(list)
    for r in rows:
        groups[r["category"]].append(r)
    return {c: summarise(v) for c, v in groups.items()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("labels")
    parser.add_argument("--images", required=True)
    parser.add_argument("--min-conf", type=float, default=None)
    parser.add_argument("--sweep", action="store_true", help="repeat at several confidence thresholds")
    parser.add_argument("--pipeline", action="store_true", help="evaluate the full recognition pipeline")
    parser.add_argument("--ai", choices=["none", "oracle"], default="none")
    parser.add_argument("--mode", choices=["single", "multiple"], default="multiple")
    args = parser.parse_args()
    labels = json.load(open(args.labels, encoding="utf-8"))
    base = load_params()
    if args.pipeline:
        rows = run_pipeline(args.images, labels, args.ai, args.mode)
        print(json.dumps(summarise_pipeline(rows), indent=1))
        return 0

    thresholds = [0.25, 0.35, 0.45, 0.50, 0.60, 0.70] if args.sweep else [args.min_conf or base.min_confidence]
    for threshold in thresholds:
        params = type(base)(**{**base.__dict__, "min_confidence": threshold})
        rows = run(args.images, labels, params)
        print(f"\n=== min_confidence {threshold} ===")
        print(json.dumps(summarise(rows), indent=1))
        if not args.sweep:
            print(json.dumps(by_category(rows), indent=1))
    return 0



# ----------------------------------------------------------------------------------------------
# Full recognition pipeline (detector + on-device classifier + vision check), with the vision check
# SIMULATED so the run is repeatable and costs nothing:
#   --ai none    the vision model is unavailable (the "outage" case)
#   --ai oracle  the vision model answers exactly as the hand label says. This is an UPPER BOUND on what
#                the real model could achieve, not a measurement of it.
# Python: python scripts/evaluate_recognition.py labels.json --images DIR --pipeline --ai oracle
# ----------------------------------------------------------------------------------------------
def run_pipeline(images_dir: str, labels: dict, ai: str, mode: str = "multiple") -> list[dict]:
    from services.scan_validation_service import prepare_image
    from scan_cv.pipeline import analyze

    rows = []
    for key, label in sorted(labels.items()):
        path = os.path.join(images_dir, key)
        try:
            prepared = prepare_image(open(path, "rb").read())
        except Exception:  # noqa: BLE001
            continue
        asked = []

        def verifier(_bytes, label=label, asked=asked):
            asked.append(1)
            if ai == "none":
                return None
            present = label["chickens"] != 0
            return {"present": present, "count": (label["chickens"] or 1) if present else 0}

        started = time.perf_counter()
        result = analyze(prepared, mode, verifier=verifier)
        ms = (time.perf_counter() - started) * 1000
        rec = result["recognition"] or {}
        recognised = rec.get("verdict") == "CONFIRMED"
        rows.append({"file": key, "category": key.split("/")[0], "labelled": label["chickens"],
                     "detected": result["total_detected"] if recognised else 0, "recognised": recognised,
                     "source": rec.get("source"), "ai_asked": bool(asked), "ms": ms, "top_conf": 0.0})
    return rows


def summarise_pipeline(rows: list[dict]) -> dict:
    pos = [r for r in rows if r["labelled"] != 0]
    neg = [r for r in rows if r["labelled"] == 0]
    scored = [r for r in rows if r["labelled"] is not None]
    ms = sorted(r["ms"] for r in rows)
    return {
        "images": len(rows), "chicken_photos": len(pos), "non_chicken_photos": len(neg),
        "image_recall": round(sum(r["recognised"] for r in pos) / len(pos), 3),
        "image_false_positive_rate": round(sum(r["recognised"] for r in neg) / len(neg), 3),
        "count_accuracy": round(sum(r["detected"] == r["labelled"] for r in scored) / len(scored), 3),
        "vision_requests": sum(r["ai_asked"] for r in rows),
        "vision_request_rate": round(sum(r["ai_asked"] for r in rows) / len(rows), 3),
        "decided_locally": round(sum(not r["ai_asked"] for r in rows) / len(rows), 3),
        "vision_rate_on_chicken_photos": round(sum(r["ai_asked"] for r in pos) / len(pos), 3),
        "vision_rate_on_non_chicken_photos": round(sum(r["ai_asked"] for r in neg) / len(neg), 3),
        "vision_rate_by_category": {c: f"{sum(r['ai_asked'] for r in rows if r['category'] == c)}/{sum(1 for r in rows if r['category'] == c)}"
                                    for c in sorted({r["category"] for r in rows})},
        "missed": [r["file"] for r in pos if not r["recognised"]],
        "false_positives": [(r["file"], r["source"]) for r in neg if r["recognised"]],
        "median_ms": round(ms[len(ms) // 2]), "p95_ms": round(ms[int(len(ms) * 0.95)]),
    }


if __name__ == "__main__":
    raise SystemExit(main())
