"""Choose the candidate's operating thresholds on the VALIDATION split only (never on test).

Runs the application's real detect() path once per (nms_iou, min_box_side) setting at a low confidence floor, then sweeps the
confidence threshold offline (a lower-confidence box cannot change which higher-confidence boxes survive greedy NMS, so this is
exact for the NMS step; the later application filters see the same boxes).

Selection rule (fixed BEFORE looking at results):
  1. keep settings with crop precision >= --min-precision and over-limit detection on crowded originals >= --min-overlimit,
     and at most --max-false-overlimit of the 1-6 crops mis-reported as "more than 6";
  2. among them maximise exact count accuracy on the 1-6 crops, then minimise MAE, then maximise F1.
Nothing here reads the test split. The chosen values are then frozen and written to the output JSON.

  python scripts/tune_pio_thresholds.py --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx \
      --out docs/pio/threshold_selection_candidate_val.json
"""
import argparse
import csv
import dataclasses
import itertools
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import evaluate_pio_detector as ev  # noqa: E402
import pio_metrics as pm  # noqa: E402
from scan_cv import detector  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402

BACKEND = ev.BACKEND


def collect(rows, dataset, split, params):
    out = []
    for r in rows:
        im = cv2.imread(os.path.join(dataset, r["file"]), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        gt = ev.load_gt(os.path.join(dataset, "labels", split, os.path.splitext(os.path.basename(r["file"]))[0] + ".txt"), w, h)
        boxes = detector.detect(im, params)
        out.append({"pred": np.array([[b["x1"], b["y1"], b["x2"], b["y2"]] for b in boxes], float).reshape(-1, 4),
                    "conf": np.array([b["confidence"] for b in boxes], float), "gt": gt})
    return out


def at_conf(images, conf):
    sel = [{"pred": i["pred"][i["conf"] >= conf], "conf": i["conf"][i["conf"] >= conf], "gt": i["gt"]} for i in images]
    return sel, [(len(i["gt"]), len(i["pred"])) for i in sel]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--detector", default="candidate", choices=["legacy", "candidate"])
    ap.add_argument("--candidate-path", default="")
    ap.add_argument("--nms", type=float, nargs="+", default=[0.4, 0.5, 0.6, 0.7])
    ap.add_argument("--min-box-side", type=float, nargs="+", default=[0.015, 0.03])
    ap.add_argument("--conf", type=float, nargs="+", default=[0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7])
    ap.add_argument("--floor", type=float, default=0.2)
    ap.add_argument("--min-precision", type=float, default=0.90)
    ap.add_argument("--min-overlimit", type=float, default=0.99)
    ap.add_argument("--max-false-overlimit", type=float, default=0.01)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if min(args.conf) < args.floor:
        print("--floor must not exceed the lowest --conf", file=sys.stderr)
        return 2
    split = "val"                                                  # hard-wired: this tool never touches test
    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    if args.detector == "candidate":
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(args.candidate_path)
    detector.reset()
    detector._get_model()
    info = detector.model_info(with_hash=True)
    if info["mode"] != args.detector:
        print(f"FAILED: requested {args.detector} but active is {info['mode']} ({info.get('fallback_reason')})", file=sys.stderr)
        return 3
    with open(os.path.join(args.dataset, "manifest.csv"), encoding="utf-8") as fh:
        manifest = [r for r in csv.DictReader(fh) if r["split"] == split]
    crops = [r for r in manifest if r["kind"] == "crop"]
    originals = [r for r in manifest if r["kind"] == "original"]

    results = []
    for nms, side in itertools.product(args.nms, args.min_box_side):
        t0 = time.time()
        base = dataclasses.replace(ScanParams(), min_confidence=args.floor, nms_iou=nms, min_box_side_fraction=side)
        raw = dataclasses.replace(base, min_box_side_fraction=1e-4, min_aspect=0.0, max_aspect=1e9, containment_suppress=2.0, max_detections=3000)
        c_imgs = collect(crops, args.dataset, split, base)
        o_imgs = collect(originals, args.dataset, split, raw)         # over-limit needs the uncapped network output
        for conf in args.conf:
            ci, cp = at_conf(c_imgs, conf)
            _, op = at_conf(o_imgs, conf)
            d = pm.detection_metrics(ci, conf)
            cm = pm.counting_metrics(cp)
            f1 = d["f1"]
            results.append({"nms_iou": nms, "min_box_side_fraction": side, "confidence": conf,
                            "crops": {"precision": d["precision"], "recall": d["recall"], "f1": f1, "exact_count_accuracy": cm["exact_count_accuracy"],
                                      "mae": cm["mae"], "bias": cm["bias"], "false_positives": d["false_positives"],
                                      "duplicates": d["duplicate_detections"], "missed": d["missed_chickens"],
                                      "false_over_limit_alarms": pm.over_limit_detection(cp)["false_over_limit_alarms"],
                                      "by_count": {k: v.get("exact_count_accuracy") for k, v in pm.counting_by_actual(cp).items()}},
                            "originals_over_limit_detected": pm.over_limit_detection(op)["over_limit_detected"]})
        print(f"nms={nms} side={side}: done in {time.time() - t0:.0f}s", flush=True)

    ok = [r for r in results if r["crops"]["precision"] >= args.min_precision and (r["originals_over_limit_detected"] or 0) >= args.min_overlimit
          and (r["crops"]["false_over_limit_alarms"] or 0) <= args.max_false_overlimit]
    pool = ok or results
    best = sorted(pool, key=lambda r: (-r["crops"]["exact_count_accuracy"], r["crops"]["mae"], -r["crops"]["f1"]))[0]
    default = next((r for r in results if r["nms_iou"] == ScanParams().nms_iou and r["min_box_side_fraction"] == ScanParams().min_box_side_fraction
                    and abs(r["confidence"] - ScanParams().min_confidence) < 1e-9), None)
    report = {"split": split, "model": info, "grid": {"nms_iou": args.nms, "min_box_side_fraction": args.min_box_side, "confidence": args.conf},
              "selection_rule": {"min_precision": args.min_precision, "min_overlimit_detection": args.min_overlimit,
                                 "max_false_overlimit": args.max_false_overlimit, "order": "exact_count_accuracy desc, mae asc, f1 desc"},
              "constraint_satisfied_by_any_setting": bool(ok), "selected": best, "production_default_setting": default, "all": results}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("selected:", json.dumps({k: best[k] for k in ("nms_iou", "min_box_side_fraction", "confidence")}), "crops:",
          {k: (round(v, 3) if isinstance(v, float) else v) for k, v in best["crops"].items() if k != "by_count"}, "overlimit:", best["originals_over_limit_detected"])
    print("production default:", default and {k: (round(v, 3) if isinstance(v, float) else v) for k, v in default["crops"].items() if k != "by_count"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
