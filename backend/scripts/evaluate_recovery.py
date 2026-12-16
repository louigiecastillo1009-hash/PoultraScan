"""Offline study: does conditional / targeted recovery help the original detector?  (Research only; nothing here is wired into the application.)

Stage 1  infer     one model per process (clean memory numbers). Caches, per image, every box down to the 0.25 weak floor (the application's own
                   `scan_cv.detector.detect`, production filters) plus latency. For `--model original` it ALSO runs
                     B = the existing recovery.recover()  (tiles, bounded, evidence-triggered)
                     C = targeted-crop inference: the original model re-run on a wider-context crop around each UNCOVERED weak box (max 3 crops)
  python scripts/evaluate_recovery.py infer --model original|pio_v1|gel_v2
Stage 2  analyse   scripts/analyze_recovery.py (complementarity, triggers, fusion, strategy table, verdict) reads the dumps; criteria are frozen in
                   docs/recovery/acceptance_criteria.yaml.

No ground truth is used by any strategy; it is only stored next to the predictions so the scorer can compare afterwards.
Never calls an AI provider. Never changes a threshold or a model file.
"""
from __future__ import annotations

import argparse
import dataclasses
import glob
import json
import os
import sys
import time

import cv2
import numpy as np

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.dirname(__file__))

from scan_cv import detector, recovery  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402
from scan_cv.counting import overlap  # noqa: E402

OUT = os.path.join(BACKEND, "docs", "recovery", "dumps")
PREP = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental")
PIO = os.path.join(BACKEND, "datasets", "prepared", "pio_detection")
DIAG = os.path.join(BACKEND, "research_local", "recognition_eval")
MODELS = {"original": "models/chicken_counter.onnx", "pio_v1": "models/candidates/poultryscan_pio_yolo_v1.onnx", "gel_v2": "models/candidates/poultryscan_gel_yolo_v2.onnx"}
CONTEXT = 0.5          # targeted crop = weak box + this share of its size on every side (same value as the object validator's second look)
MAX_CROPS = 3          # hard bound on targeted crops per photo
MIN_CROP = 160         # px; a smaller crop is not worth a call


def norm(p):
    return p.replace(chr(92), "/")


def pools():
    """name -> list[(image_path, label_path | None)]"""
    out = {}
    for role, sub in (("dev", "heldout_dev"), ("final", "heldout_test")):
        files = sorted(glob.glob(os.path.join(PREP, "images", sub, "*.jpg")))
        out[f"gel_{role}"] = [(norm(f), norm(f).replace("/images/", "/labels/")[:-4] + ".txt") for f in files]
    for role, split in (("dev", "val"), ("final", "test")):
        files = sorted(norm(f) for f in glob.glob(os.path.join(PIO, "images", split, "*__c*.jpg")))
        out[f"pio_{role}"] = [(f, norm(PIO) + "/labels/" + f.split("/images/")[1][:-4] + ".txt") for f in files]
    files = sorted(norm(f) for f in glob.glob(os.path.join(DIAG, "*", "*.jpg")))
    out["diag"] = [(f, None) for f in files]
    return out


def read_gt(label_path, w, h):
    if label_path is None:
        return None
    rows = []
    for ln in open(label_path):
        p = ln.split()
        if len(p) == 5:
            xc, yc, bw, bh = (float(v) for v in p[1:])
            rows.append([(xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h])
    return rows


def rss_mb():
    import psutil
    return psutil.Process().memory_info().rss / 1048576


def uncovered(box_list, params, weak):
    return recovery.uncovered_weak(box_list, weak, params)


def targeted_crops(image, boxes, weak, params, max_crops=MAX_CROPS):
    """Strategy C. Re-run the SAME model on a wider-context crop around each uncovered weak box (strongest first, at most `max_crops`).
    A crop box is kept if it clears the normal confidence threshold on the crop pass and does not duplicate an existing box;
    a weak box is promoted only if the crop pass independently finds a box at the same place. Coordinates are mapped back to the full image."""
    h, w = image.shape[:2]
    cands = sorted(uncovered(boxes, params, weak), key=lambda b: -b["confidence"])[:max_crops]
    added, info = [], {"crops": 0, "added": 0}
    for wb in cands:
        bw, bh = wb["x2"] - wb["x1"], wb["y2"] - wb["y1"]
        x1 = int(max(0, wb["x1"] - CONTEXT * bw)); y1 = int(max(0, wb["y1"] - CONTEXT * bh))
        x2 = int(min(w, wb["x2"] + CONTEXT * bw)); y2 = int(min(h, wb["y2"] + CONTEXT * bh))
        if min(x2 - x1, y2 - y1) < MIN_CROP:                      # too small to gain anything: grow to the minimum around the centre
            cx, cy = (wb["x1"] + wb["x2"]) / 2, (wb["y1"] + wb["y2"]) / 2
            half = MIN_CROP / 2
            x1, x2 = int(max(0, cx - half)), int(min(w, cx + half)); y1, y2 = int(max(0, cy - half)), int(min(h, cy + half))
        if x2 - x1 < 32 or y2 - y1 < 32:
            continue
        crop = image[y1:y2, x1:x2]
        info["crops"] += 1
        for b in detector.detect(crop, params):                    # production filters on the crop; letterbox upscales small crops
            if b["confidence"] < params.min_confidence:
                continue
            m = {"x1": b["x1"] + x1, "y1": b["y1"] + y1, "x2": b["x2"] + x1, "y2": b["y2"] + y1, "confidence": b["confidence"]}
            # the crop's own edge cuts birds: a box touching an interior crop edge is not a whole bird
            if detector._touches_interior_edge(b, 0, 0, x2 - x1, y2 - y1, 10 ** 9, 10 ** 9):
                continue
            if any(overlap(k, m)[0] >= 0.3 or overlap(k, m)[1] >= params.containment_suppress for k in boxes + added):
                continue
            added.append(m)
    info["added"] = len(added)
    return boxes + added, info


def infer(model: str, limit: int = 0):
    path = os.path.join(BACKEND, MODELS[model])
    detector.EXPLICIT_OVERRIDE = True
    detector.MODEL_PATH = path
    detector.reset()
    params = ScanParams()
    floor = dataclasses.replace(params, min_confidence=min(params.weak_floor, params.min_confidence))
    os.makedirs(OUT, exist_ok=True)
    rss0 = rss_mb()
    detector._get_model()
    info = detector.model_info(with_hash=True)
    if info["file"] != os.path.basename(path) or not info["loaded"] or info["fallback_reason"]:
        raise SystemExit(f"{model}: detector did not load as intended: {info}")
    peak = rss_mb()
    for name, items in pools().items():
        if limit:
            items = items[:limit]
        recs = []
        t_pool = time.time()
        for i, (img_path, lab_path) in enumerate(items):
            image = cv2.imread(img_path)
            if image is None:
                continue
            h, w = image.shape[:2]
            t = time.perf_counter()
            raw = detector.detect(image, floor)
            t_std = (time.perf_counter() - t) * 1000
            rec = {"file": os.path.relpath(img_path, BACKEND).replace(chr(92), "/"), "w": w, "h": h, "gt": read_gt(lab_path, w, h),
                   "raw": [[b["x1"], b["y1"], b["x2"], b["y2"], b["confidence"]] for b in raw], "ms_standard": t_std}
            if model == "original":
                boxes = [b for b in raw if b["confidence"] >= params.min_confidence]
                weak = [b for b in raw if b["confidence"] < params.min_confidence]
                t = time.perf_counter()
                rb, rinfo = recovery.recover(image, boxes, weak, params)
                rec["B"] = {"boxes": [[b["x1"], b["y1"], b["x2"], b["y2"], b["confidence"]] for b in rb], "ms": (time.perf_counter() - t) * 1000,
                            "info": {k: rinfo[k] for k in ("triggered", "reasons", "tiles", "added", "promoted", "timed_out", "refused", "skipped")}}
                t = time.perf_counter()
                cb, cinfo = targeted_crops(image, boxes, weak, params)
                rec["C"] = {"boxes": [[b["x1"], b["y1"], b["x2"], b["y2"], b["confidence"]] for b in cb], "ms": (time.perf_counter() - t) * 1000, "info": cinfo}
                rec["signals"] = recovery.signals(boxes, weak, w, h, params)
            recs.append(rec)
            peak = max(peak, rss_mb())
            if (i + 1) % 40 == 0:
                print(f"[{model}/{name}] {i + 1}/{len(items)}  {time.time() - t_pool:.0f}s  rss {rss_mb():.0f} MB", flush=True)
        json.dump({"model": model, "sha256": info["sha256"], "mode": info["mode"], "file": info["file"], "pool": name, "params_floor": floor.min_confidence,
                   "rss_before_load_mb": rss0, "peak_rss_mb": peak, "records": recs}, open(os.path.join(OUT, f"{model}_{name}.json"), "w"))
        print(f"[{model}/{name}] wrote {len(recs)} records", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="stage", required=True)
    i = sub.add_parser("infer")
    i.add_argument("--model", required=True, choices=list(MODELS))
    i.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    infer(a.model, a.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
