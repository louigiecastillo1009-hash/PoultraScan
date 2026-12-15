"""CPU / memory benchmark of ONE detector in a fresh process (so cold start and RSS are not polluted by another model).

  python scripts/benchmark_detector_resources.py --detector legacy    --out docs/pio/resources_legacy.json
  python scripts/benchmark_detector_resources.py --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --out docs/pio/resources_candidate.json

Run both on an otherwise idle machine, back to back. Uses the application's detect() with production parameters and the production
single-thread ONNX setting. Local numbers do NOT establish production capacity (different CPU, container limits, concurrency).
"""
import argparse
import csv
import json
import os
import platform
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="legacy", choices=["legacy", "candidate"])
    ap.add_argument("--candidate-path", default="")
    ap.add_argument("--dataset", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--split", default="val")
    ap.add_argument("--per-group", type=int, default=20)
    ap.add_argument("--originals", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    if args.detector == "candidate":
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(args.candidate_path)

    import cv2
    import numpy as np
    import psutil

    proc = psutil.Process()
    rss0 = proc.memory_info().rss / 1048576
    from scan_cv import detector
    from scan_cv.config import ScanParams

    t0 = time.perf_counter()
    detector._get_model()
    cold = time.perf_counter() - t0
    info = detector.model_info(with_hash=True)
    if info["mode"] != args.detector:
        print(f"FAILED: requested {args.detector}, active {info['mode']} ({info.get('fallback_reason')})", file=sys.stderr)
        return 3
    rss_loaded = proc.memory_info().rss / 1048576

    with open(os.path.join(args.dataset, "manifest.csv"), encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["split"] == args.split]
    params = ScanParams()
    peak = rss_loaded

    def run(paths):
        nonlocal peak
        for p in paths[: args.warmup]:
            detector.detect(cv2.imread(p), params)
        times = []
        for p in paths:
            im = cv2.imread(p)
            t = time.perf_counter()
            detector.detect(im, params)
            times.append((time.perf_counter() - t) * 1000)
            peak = max(peak, proc.memory_info().rss / 1048576)
        return {"n": len(times), "median_ms": round(float(np.median(times)), 1), "mean_ms": round(float(np.mean(times)), 1),
                "p95_ms": round(float(np.percentile(times, 95)), 1)}

    groups = {}
    for n in (1, 3, 6):                              # crop count is the manifest's chicken count
        paths = sorted(os.path.join(args.dataset, r["file"]) for r in rows if r["kind"] == "crop" and int(r["boxes"]) == n)
        if paths:
            groups[f"crops_{n}_chickens"] = run(paths[: args.per_group + args.warmup])
    originals = sorted(os.path.join(args.dataset, r["file"]) for r in rows if r["kind"] == "original")
    groups["crowded_full_frame"] = run(originals[: args.originals + args.warmup])
    report = {"detector": info, "python": platform.python_version(), "machine": platform.processor() or platform.machine(),
              "onnx_threads": detector._threads(), "cold_load_s": round(cold, 2),
              "rss_mb": {"before_import": round(rss0), "after_load": round(rss_loaded), "peak_during_inference": round(peak)},
              "latency": groups,
              "caveat": "local single-thread CPU, idle machine; not a production capacity claim"}
    print(json.dumps(report, indent=2))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(report, open(args.out, "w"), indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
