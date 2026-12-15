"""Benchmark a chicken detector on the prepared PIO dataset with the application's OWN inference code.

    # existing production detector (default model file)
    python scripts/evaluate_pio_detector.py --split test --label baseline_legacy --out docs/pio/eval_baseline_test.json
    # a candidate ONNX (selected through the same SCAN_DETECTOR_MODEL switch the server uses)
    SCAN_DETECTOR_MODEL=models/candidates/poultryscan_pio_yolo_v1.onnx python scripts/evaluate_pio_detector.py --split test --label candidate

Inference is `scan_cv.detector.detect` (letterbox, ONNX Runtime CPU, NMS, production false-positive filters), so the number
is what the scanner would actually produce. `--mode raw` switches the application's size/aspect/count filters off to measure
the network itself (needed on crowded originals, where the production filters and its 50-box cap would dominate the result).

Rules this script enforces: thresholds are never tuned on the split being scored; the `test` split is for the FINAL comparison
only; results are labelled with the model file hash so a number can always be traced to an artifact.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import hashlib
import json
import os
import platform
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import pio_common as pc  # noqa: E402
import pio_metrics as pm  # noqa: E402
from scan_cv import detector  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rss_mb() -> float:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1048576
    except Exception:  # noqa: BLE001
        return float("nan")


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def params_for(mode: str, floor: float, nms_iou: float | None = None, min_box_side: float | None = None) -> ScanParams:
    base = ScanParams()
    if nms_iou is not None:
        base = dataclasses.replace(base, nms_iou=nms_iou)
    if min_box_side is not None:
        base = dataclasses.replace(base, min_box_side_fraction=min_box_side)
    if mode == "raw":   # the network's own output: no application filters, no 50-box cap
        return dataclasses.replace(base, min_confidence=floor, min_box_side_fraction=1e-4, min_aspect=0.0, max_aspect=1e9,
                                   containment_suppress=2.0, max_detections=3000)
    return dataclasses.replace(base, min_confidence=floor)


def load_gt(label_path: str, w: int, h: int) -> np.ndarray:
    rep = pc.read_label_file(label_path)
    return np.array([[(xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h]
                     for _, xc, yc, bw, bh in rep.rows], dtype=float).reshape(-1, 4)


def evaluate(dataset: str, split: str, subset: str, mode: str, floor: float, operating: float, limit: int, seed: int,
             nms_iou: float | None = None, min_box_side: float | None = None) -> dict:
    with open(os.path.join(dataset, "manifest.csv"), encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["split"] == split and (subset == "all" or r["kind"] == subset.rstrip("s"))]
    if limit:
        import random
        random.Random(seed).shuffle(rows)
        rows = rows[:limit]
    params = params_for(mode, floor, nms_iou, min_box_side)
    detector._get_model()                                  # load once; cold start is measured separately by benchmark_detector_resources
    images, pairs, latency, mem, records = [], [], [], [], []
    for r in rows:
        path = os.path.join(dataset, r["file"])
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        gt = load_gt(os.path.join(dataset, "labels", split, os.path.splitext(os.path.basename(r["file"]))[0] + ".txt"), w, h)
        t0 = time.perf_counter()
        boxes = detector.detect(im, params)
        latency.append((time.perf_counter() - t0) * 1000)
        mem.append(rss_mb())
        pred = np.array([[b["x1"], b["y1"], b["x2"], b["y2"]] for b in boxes], dtype=float).reshape(-1, 4)
        conf = np.array([b["confidence"] for b in boxes], dtype=float)
        images.append({"pred": pred, "conf": conf, "gt": gt, "kind": r["kind"]})
        pairs.append((len(gt), int((conf >= operating).sum())))
        keep = conf >= operating
        records.append({"file": r["file"], "kind": r["kind"], "gt": np.round(gt, 1).tolist(),
                        "pred": np.round(pred[keep], 1).tolist(), "conf": np.round(conf[keep], 4).tolist()})
    det = pm.detection_metrics(images, operating)
    return {
        "images": len(images), "subset": subset, "mode": mode,
        "detection": det,
        "counting": pm.counting_metrics(pairs),
        "counting_by_actual_count": pm.counting_by_actual(pairs),
        "over_limit": pm.over_limit_detection(pairs),
        "latency_ms": {"median": float(np.median(latency)) if latency else None, "p95": float(np.percentile(latency, 95)) if latency else None,
                       "mean": float(np.mean(latency)) if latency else None},
        "peak_rss_mb": float(np.nanmax(mem)) if mem else None,
        "_records": records,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--split", default="val", choices=["train", "val", "test"])
    ap.add_argument("--subset", default="all", choices=["all", "originals", "crops"])
    ap.add_argument("--mode", default="both", choices=["production", "raw", "both"])
    ap.add_argument("--floor", type=float, default=0.01, help="lowest confidence kept for the mAP curve")
    ap.add_argument("--conf", type=float, default=ScanParams().min_confidence, help="operating threshold for P / R / counts (production default)")
    ap.add_argument("--limit", type=int, default=0, help="score a seeded random sample of this many images (0 = all)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--label", default="detector")
    ap.add_argument("--detector", default="legacy", choices=["legacy", "candidate"],
                    help="which detector MUST be active. A candidate that cannot load makes the run FAIL (no silent fallback).")
    ap.add_argument("--candidate-path", default="", help="ONNX file for --detector candidate")
    ap.add_argument("--nms-iou", type=float, default=None, help="override ScanParams.nms_iou (tune on val only)")
    ap.add_argument("--min-box-side", type=float, default=None, help="override ScanParams.min_box_side_fraction (production mode)")
    ap.add_argument("--dump", default="", help="also write per-image predictions (boxes at the operating threshold) here, for visual comparison")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    if os.getenv("SCAN_DETECTOR_MODEL"):
        print("SCAN_DETECTOR_MODEL is set and would override the detector selection; unset it and use --detector.", file=sys.stderr)
        return 2
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_CANDIDATE_PATH", None)
    if args.detector == "candidate":
        if not args.candidate_path:
            print("--detector candidate needs --candidate-path", file=sys.stderr)
            return 2
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(args.candidate_path)
    detector.reset()
    try:
        detector._get_model()
    except Exception as exc:  # noqa: BLE001
        print(f"FAILED: detector could not load: {exc}", file=sys.stderr)
        return 3
    info = detector.model_info(with_hash=True)
    if info["mode"] != args.detector:
        print(f"FAILED EVALUATION: requested '{args.detector}' but the active detector is '{info['mode']}' "
              f"({info.get('fallback_reason')}). Not a valid {args.detector} result.", file=sys.stderr)
        return 3
    model = detector._active["path"]
    modes = ["production", "raw"] if args.mode == "both" else [args.mode]
    subsets = ["crops", "originals"] if args.subset == "all" else [args.subset]
    report = {"label": args.label, "split": args.split, "dataset": os.path.relpath(args.dataset, BACKEND),
              "model": {"path": os.path.relpath(model, BACKEND), "sha256": file_sha256(model), "size_mb": round(os.path.getsize(model) / 1048576, 2),
                        "active": info, "input_size": detector._input_size, "output_layout": detector._layout},
              "overrides": {"nms_iou": args.nms_iou, "min_box_side_fraction": args.min_box_side},
              "environment": {"python": platform.python_version(), "machine": platform.machine(), "cpu_threads_for_onnx": detector._threads(),
                              "note": "single-thread CPU, same as the production default (SCAN_ONNX_THREADS=1)"},
              "operating_confidence": args.conf, "floor": args.floor, "results": {}}
    dump = {}
    for mode in modes:
        for subset in subsets:
            key = f"{subset}/{mode}"
            res = evaluate(args.dataset, args.split, subset, mode, args.floor, args.conf, args.limit, args.seed, args.nms_iou, args.min_box_side)
            dump[key] = res.pop("_records")
            report["results"][key] = res
            d, c = report["results"][key]["detection"], report["results"][key]["counting"]
            print(f"[{args.label}] {args.split} {key}: images={d['images']} P={d['precision']} R={d['recall']} mAP50={d['mAP50']:.3f} "
                  f"count_acc={c.get('exact_count_accuracy')} latency_ms={report['results'][key]['latency_ms']['median']:.0f}")
    if args.dump:
        os.makedirs(os.path.dirname(os.path.abspath(args.dump)), exist_ok=True)
        with open(args.dump, "w", encoding="utf-8") as fh:
            json.dump({"label": args.label, "split": args.split, "model_sha256": report["model"]["sha256"], "operating_confidence": args.conf, "records": dump}, fh)
        print("wrote", args.dump)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
        print("wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
