"""Does a higher INFERENCE resolution help small / edge chickens? (PyTorch checkpoint, VALIDATION split only.)

Evaluates one checkpoint at several imgsz values on the 1-6 chicken crops of the validation split with the application's thresholds
(confidence 0.5, NMS IoU 0.5). It is an investigation, not the production path (production uses the ONNX file at 640). The final test split is
never read: the split is hard-wired.

  python scripts/investigate_inference_resolution.py --pt models/candidates/poultryscan_pio_yolo_v1.pt --sizes 640 800 960 --out docs/pio_v2/resolution_val_v1.json
"""
import argparse
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pt", required=True)
    ap.add_argument("--dataset", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--sizes", type=int, nargs="+", default=[640, 800, 960])
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    import cv2
    import numpy as np
    from ultralytics import YOLO

    import evaluate_pio_detector as ev
    import pio_metrics as pm

    split = "val"
    rows = [r for r in csv.DictReader(open(os.path.join(args.dataset, "manifest.csv"), encoding="utf-8")) if r["split"] == split and r["kind"] == "crop"]
    model = YOLO(args.pt)
    report = {"pt": args.pt, "split": split, "images": len(rows), "conf": args.conf, "iou": args.iou, "sizes": {}}
    for size in args.sizes:
        images, pairs, lat = [], [], []
        for r in rows:
            im = cv2.imread(os.path.join(args.dataset, r["file"]))
            h, w = im.shape[:2]
            gt = ev.load_gt(os.path.join(args.dataset, "labels", split, os.path.splitext(os.path.basename(r["file"]))[0] + ".txt"), w, h)
            t = time.perf_counter()
            res = model.predict(im, imgsz=size, conf=0.05, iou=args.iou, verbose=False, device="cpu", max_det=300)[0].boxes
            lat.append((time.perf_counter() - t) * 1000)
            pred, conf = res.xyxy.cpu().numpy().reshape(-1, 4), res.conf.cpu().numpy()
            images.append({"pred": pred, "conf": conf, "gt": gt})
            pairs.append((len(gt), int((conf >= args.conf).sum())))
        d = pm.detection_metrics(images, args.conf)
        c = pm.counting_metrics(pairs)
        by = pm.counting_by_actual(pairs)
        report["sizes"][str(size)] = {"precision": d["precision"], "recall": d["recall"], "f1": d["f1"], "mAP50": d["mAP50"],
                                      "exact_count_accuracy": c["exact_count_accuracy"], "mae": c["mae"], "bias": c["bias"],
                                      "exact_by_count": {k: v.get("exact_count_accuracy") for k, v in by.items() if v.get("images")},
                                      "median_latency_ms_cpu_pytorch": float(np.median(lat))}
        print(size, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in report["sizes"][str(size)].items() if k != "exact_by_count"}, flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump(report, open(args.out, "w"), indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
