"""Before/after benchmark for the Chicken Object Validator on IDENTICAL images.

  existing  = the final-photo pipeline as it was: detector -> counting -> photo-level recognition (one chicken
              anywhere confirms the photo; every confident box is kept).
  improved  = the same pipeline plus per-candidate object validation (scan_cv/object_validation.py).

Images: the hand-labelled recognition set (research_local/recognition_eval/labels.json). Those labels were written by
looking at each photo; they are NOT an independent annotator's and carry no bounding boxes, so precision / recall
below are COUNT-LEVEL approximations (matched = min(detected, labelled)), never box-level detection metrics.

The labelled set has no real "chicken beside equipment" photos, which is the actual failure mode, so `--composites N`
also builds N SYNTHETIC scenes (a clear chicken photo next to an equipment photo). They exercise the real detector,
the real on-device classifier and the real validator on real pixels, but they are synthetic and say so in the report.

Vision modes
  default   no network: the improved pipeline can only verify candidates the on-device classifier recognises; every
            other candidate is reported as needing a vision request (that is the API workload) and the scan is
            "unresolved". Nothing is sent anywhere.
  --live    uses the app's configured vision providers (utils.chicken_verifier) for BOTH pipelines. It sends the
            evaluation images to those providers and spends free-tier quota, so it is explicit, limited by
            --limit-per-category, and never the default.

Usage (from backend/):
    python scripts/evaluate_object_validation.py [--live] [--limit-per-category 8] [--composites 8] [--out report.json]
"""
from __future__ import annotations

import argparse
import dataclasses
import io
import json
import os
import statistics
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from scan_cv import pipeline  # noqa: E402
from scan_cv.config import load_params  # noqa: E402

NEGATIVE = {"equipment_objects", "empty_scenes", "humans", "other_animals", "other_birds"}
CLEAR_CHICKEN = ("brown_red_hen", "rooster", "black_chicken")


_last_call = [0.0]
THROTTLE_S = 2.3          # live mode only: stays under the app's own 30 requests / minute limiter


class Counter:
    """Counts provider requests so the API cost per scan is measured, not assumed."""

    def __init__(self, fn, throttle: bool = False):
        self.fn, self.calls, self.throttle = fn, 0, throttle

    def __call__(self, *args):
        self.calls += 1
        if self.throttle:
            wait = THROTTLE_S - (time.monotonic() - _last_call[0])
            if wait > 0:
                time.sleep(wait)
            _last_call[0] = time.monotonic()
        return self.fn(*args)


def rss_mb() -> float | None:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 2 ** 20
    except Exception:  # noqa: BLE001
        return None


def jpeg(image: np.ndarray) -> bytes:
    return cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()


def make_composites(root: str, labels: dict, n: int) -> list[tuple[str, np.ndarray, int, str]]:
    """Synthetic scenes: [clear chicken photo | equipment photo]. Expected count = the chicken photo's label."""
    chickens = [k for k, v in sorted(labels.items()) if k.split("/")[0] in CLEAR_CHICKEN and v["chickens"] == 1]
    equipment = [k for k, v in sorted(labels.items()) if k.split("/")[0] == "equipment_objects"]
    out = []
    for i in range(min(n, len(chickens), len(equipment))):
        a, b = cv2.imread(f"{root}/{chickens[i]}"), cv2.imread(f"{root}/{equipment[i]}")
        if a is None or b is None:
            continue
        height = 640
        a = cv2.resize(a, (int(a.shape[1] * height / a.shape[0]), height))
        b = cv2.resize(b, (int(b.shape[1] * height / b.shape[0]), height))
        out.append((f"composite/{i + 1:02d}", np.hstack([a, b]), 1, f"{chickens[i]} + {equipment[i]}"))
    return out


def run_one(data: bytes, params, object_verifier, whole_photo):
    started = time.perf_counter()
    result = pipeline.analyze(data, "multiple", params, verifier=whole_photo, object_verifier=object_verifier)
    return result, (time.perf_counter() - started) * 1000


def summarise(rows: list[dict]) -> dict:
    scored = [r for r in rows if r["labelled"] is not None]
    pos = [r for r in rows if r["labelled"] != 0]
    neg = [r for r in rows if r["labelled"] == 0]
    matched = sum(min(r["detected"], r["labelled"]) for r in scored)
    detected = sum(r["detected"] for r in scored)
    expected = sum(r["labelled"] for r in scored)
    lat = sorted(r["ms"] for r in rows)
    p95 = lat[min(len(lat) - 1, int(round(0.95 * (len(lat) - 1))))] if lat else None
    ok = [r for r in pos if r["labelled"] and r["accepted"] and r["detected"] == r["labelled"]]
    return {
        "images": len(rows), "scored_for_count": len(scored),
        "count_precision": round(matched / detected, 3) if detected else None,
        "count_recall": round(matched / expected, 3) if expected else None,
        "extra_chickens_reported": sum(max(0, r["detected"] - r["labelled"]) for r in scored),
        "missed_chickens": sum(max(0, r["labelled"] - r["detected"]) for r in scored),
        "exact_count_accuracy": round(sum(r["detected"] == r["labelled"] for r in scored) / len(scored), 3) if scored else None,
        "count_mae": round(statistics.mean(abs(r["detected"] - r["labelled"]) for r in scored), 3) if scored else None,
        "non_chicken_photos": len(neg),
        "non_chicken_photos_saved_as_chickens": sum(1 for r in neg if r["accepted"] and r["detected"] > 0),
        "invalid_completed_records": sum(r["detected"] for r in neg if r["accepted"]),
        "legitimate_scans_rejected": sum(1 for r in pos if r["labelled"] and not r["accepted"]),
        "chicken_photos": len([r for r in pos if r["labelled"]]),
        "over_limit_photos_flagged": f"{sum(1 for r in rows if (r['labelled'] or 0) > 6 and r['code'] == 'TOO_MANY_CHICKENS')}/{sum(1 for r in rows if (r['labelled'] or 0) > 6)}",
        "usable_correctly_counted_scans": len(ok),
        "unresolved_scans": sum(1 for r in rows if r["code"] == "UNVERIFIED_OBJECTS"),
        "latency_ms_mean": round(statistics.mean(lat), 1) if lat else None, "latency_ms_p95": round(p95, 1) if p95 else None,
        "provider_requests_per_scan": round(statistics.mean(r["calls"] for r in rows), 2) if rows else None,
        "peak_rss_mb": max((r["rss"] for r in rows if r["rss"]), default=None),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--labels", default="research_local/recognition_eval/labels.json")
    ap.add_argument("--images", default="research_local/recognition_eval")
    ap.add_argument("--live", action="store_true", help="use the configured vision providers (sends images, spends quota)")
    ap.add_argument("--limit-per-category", type=int, default=0, help="0 = all (offline); recommended 6-8 with --live")
    ap.add_argument("--composites", type=int, default=8)
    ap.add_argument("--out")
    args = ap.parse_args()

    labels = json.load(open(args.labels, encoding="utf-8"))
    if args.live:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
        from services.scan_validation_service import _object_check, _vision_check
        ask, whole = _object_check, _vision_check
    else:
        ask, whole = None, (lambda image_bytes: None)          # no network: provider "unavailable"
    params = dataclasses.replace(load_params(), segmentation=False)

    per_cat: dict[str, int] = defaultdict(int)
    items: list[tuple[str, np.ndarray | None, int | None, str]] = []
    for key, lab in sorted(labels.items()):
        cat = key.split("/")[0]
        if args.limit_per_category and per_cat[cat] >= args.limit_per_category:
            continue
        per_cat[cat] += 1
        items.append((key, None, lab["chickens"], cat))
    for name, img, expected, note in make_composites(args.images, labels, args.composites):
        items.append((name, img, expected, "composite"))

    results = {"existing": [], "improved": []}
    for key, img, expected, cat in items:
        if img is None:
            img = cv2.imread(f"{args.images}/{key}")
            if img is None:
                continue
        data = jpeg(img)
        for name, object_verifier in (("existing", None), ("improved", ask if args.live else (lambda *a: None))):
            counted_whole = Counter(whole, throttle=args.live)
            counted_ask = Counter(object_verifier, throttle=args.live) if object_verifier else None
            try:
                result, ms = run_one(data, params, counted_ask, counted_whole)
            except Exception as exc:  # noqa: BLE001
                print(f"{name} failed on {key}: {type(exc).__name__}", file=sys.stderr)
                continue
            ov = result.get("object_validation") or {}
            results[name].append({
                "file": key, "category": cat, "labelled": expected, "detected": result["total_detected"],
                "accepted": result["accepted"], "code": result["guidance"]["code"], "ms": ms,
                "calls": counted_whole.calls + (counted_ask.calls if counted_ask else 0), "rss": rss_mb(),
                "rejected": ov.get("rejected"), "unresolved": ov.get("unresolved"), "verified": ov.get("verified"),
                "locally_verified": sum(1 for c in ov.get("candidates", []) if c["source"] == "local_classifier"),
                "candidates": len(ov.get("candidates", [])),
            })
            print(f"{key:36s} {name:8s} labelled={expected!s:4s} detected={result['total_detected']} "
                  f"accepted={result['accepted']!s:5s} {result['guidance']['code']}", flush=True)

    report = {"mode": "live-vision" if args.live else "offline (no vision provider)",
              "caveats": ["labels are self-labelled by looking at the photos, not an independent annotator",
                          "precision/recall are count-level approximations (no box ground truth)",
                          "composite scenes are synthetic",
                          "segmentation disabled in both pipelines; latency excludes it"],
              "all_real_photos": {k: summarise([r for r in v if r["category"] != "composite"]) for k, v in results.items()},
              "synthetic_composites": {k: summarise([r for r in v if r["category"] == "composite"]) for k, v in results.items()},
              "by_category": {k: {c: summarise([r for r in v if r["category"] == c]) for c in sorted({r["category"] for r in v})}
                              for k, v in results.items()}}
    imp = [r for r in results["improved"] if r["candidates"]]
    if imp:
        total = sum(r["candidates"] for r in imp)
        local = sum(r["locally_verified"] for r in imp)
        report["validator_workload"] = {"candidate_boxes": total, "verified_locally_no_api": local,
                                        "needing_vision_request": total - local,
                                        "share_needing_vision": round((total - local) / total, 3)}
    print(json.dumps({k: report[k] for k in ("mode", "all_real_photos", "synthetic_composites", "validator_workload") if k in report}, indent=2))
    if args.out:
        json.dump(report, open(args.out, "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
