"""DEV-ONLY (needs torch + ultralytics): PyTorch checkpoint vs its exported ONNX, on identical images.

    python scripts/verify_onnx_parity.py --pt models/chicken_counter.pt --onnx models/chicken_counter.onnx \
        --images datasets/prepared/pio_detection/images/val --limit 40 --out docs/pio/parity_legacy.json

PyTorch runs through Ultralytics (its own letterbox + NMS). The ONNX runs through the SERVER'S code path
(`scan_cv.detector.detect`), because that is what must match in production. Both use confidence 0.5 and the same IoU.
Reported: count equality, matched boxes at IoU >= 0.5, mean IoU of matches, mean absolute confidence gap, and the
export contract (input/output shapes, opset). Differences from the application's extra false-positive filters are
removed by evaluating with the raw filter settings.
"""
from __future__ import annotations

import argparse
import dataclasses
import glob
import json
import os
import sys

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND)
sys.path.insert(0, os.path.dirname(__file__))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pt", required=True)
    ap.add_argument("--onnx", required=True)
    ap.add_argument("--images", required=True)
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--glob", default="*.jpg", help="file pattern inside --images, e.g. '*__c*.jpg' (1-6 chicken crops) or 'C-*.jpg'")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    os.environ["SCAN_DETECTOR_MODEL"] = os.path.abspath(args.onnx)

    import cv2
    import numpy as np
    import onnx
    from ultralytics import YOLO

    import pio_metrics as pm
    from scan_cv import detector
    from scan_cv.config import ScanParams

    paths = sorted(glob.glob(os.path.join(args.images, args.glob)))[: args.limit]
    if not paths:
        print("no images found", file=sys.stderr)
        return 2
    pt = YOLO(args.pt)
    raw = dataclasses.replace(ScanParams(), min_confidence=args.conf, nms_iou=args.iou, min_box_side_fraction=0.0, min_aspect=0.0,
                              max_aspect=1e9, containment_suppress=2.0, max_detections=3000)
    rows, ious, gaps = [], [], []
    for p in paths:
        im = cv2.imread(p)
        res = pt.predict(im, imgsz=640, conf=args.conf, iou=args.iou, verbose=False, device="cpu", max_det=3000)[0].boxes
        a = res.xyxy.cpu().numpy().reshape(-1, 4)
        ca = res.conf.cpu().numpy()
        boxes = detector.detect(im, raw)
        b = np.array([[x["x1"], x["y1"], x["x2"], x["y2"]] for x in boxes], float).reshape(-1, 4)
        cb = np.array([x["confidence"] for x in boxes], float)
        m = pm.iou_matrix(a, b)
        used = set()
        for i in np.argsort(-ca):
            if m.shape[1] == 0:
                break
            j = int(np.argmax([m[i, k] if k not in used else -1 for k in range(m.shape[1])]))
            if j not in used and m[i, j] >= 0.5:
                used.add(j)
                ious.append(float(m[i, j]))
                gaps.append(abs(float(ca[i]) - float(cb[j])))
        rows.append({"image": os.path.basename(p), "pytorch": len(a), "onnx": len(b), "matched": len(used)})
    model = onnx.load(args.onnx)
    sess = detector._get_model()
    report = {
        "pt": args.pt, "onnx": args.onnx, "images": len(rows), "confidence": args.conf, "iou": args.iou,
        "identical_counts": sum(r["pytorch"] == r["onnx"] for r in rows),
        "total_boxes": {"pytorch": sum(r["pytorch"] for r in rows), "onnx": sum(r["onnx"] for r in rows), "matched_iou_0.5": sum(r["matched"] for r in rows)},
        "glob": args.glob,
        "count_difference": {"mean_abs": float(np.mean([abs(r["pytorch"] - r["onnx"]) for r in rows])),
                             "within_1": sum(abs(r["pytorch"] - r["onnx"]) <= 1 for r in rows),
                             "max_abs": max(abs(r["pytorch"] - r["onnx"]) for r in rows)},
        "match_rate": {"of_pytorch_boxes": sum(r["matched"] for r in rows) / max(1, sum(r["pytorch"] for r in rows)),
                       "of_onnx_boxes": sum(r["matched"] for r in rows) / max(1, sum(r["onnx"] for r in rows))},
        "mean_matched_iou": float(np.mean(ious)) if ious else None,
        "mean_abs_confidence_gap": float(np.mean(gaps)) if gaps else None,
        "contract": {"opset": [o.version for o in model.opset_import if o.domain in ("", "ai.onnx")],
                     "input": [sess.get_inputs()[0].name, sess.get_inputs()[0].shape, sess.get_inputs()[0].type],
                     "output": [sess.get_outputs()[0].name, sess.get_outputs()[0].shape]},
        "per_image": rows,
        "note": "PyTorch uses Ultralytics preprocessing; the ONNX goes through scan_cv.detector (OpenCV letterbox). Small differences are expected.",
    }
    print(json.dumps({k: v for k, v in report.items() if k != "per_image"}, indent=2))
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        json.dump(report, open(args.out, "w"), indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
