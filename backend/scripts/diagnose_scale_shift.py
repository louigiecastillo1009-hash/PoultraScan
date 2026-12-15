"""Does a detector fail on side-view chickens because of APPARENT SIZE (scale prior) or because of APPEARANCE / viewpoint?

Each photograph is pasted, shrunk by a factor s, onto a larger mid-grey canvas (the detector then letterboxes the canvas, so the chickens
appear s times smaller). If a detector recovers the chickens at small s, its failure at s = 1 is mostly a scale-prior problem; if it
still finds nothing, appearance/viewpoint is the problem. Counts are for boxes whose centre lies inside the pasted photograph.

NOT an accuracy benchmark: the photographs have no independent ground truth (and are ~10 distinct web/stock images, see docs/PIO_V2_*).
  python scripts/diagnose_scale_shift.py --images static/debug_uploads --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx \
      --out docs/pio_v2/scale_shift_diagnosis.json
"""
import argparse
import dataclasses
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import pio_common as pc  # noqa: E402
from scan_cv import detector  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402


def groups(paths, max_hamming=6):
    hs = [pc.dhash(cv2.imread(p)) for p in paths]
    par = list(range(len(paths)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            if pc.hamming(hs[i], hs[j]) <= max_hamming:
                par[find(i)] = find(j)
    out = {}
    for i in range(len(paths)):
        out.setdefault(find(i), []).append(i)
    return list(out.values())


def on_canvas(im, s):
    h, w = im.shape[:2]
    ch, cw = int(round(h / s)), int(round(w / s))
    canvas = np.full((ch, cw, 3), 114, np.uint8)
    y0, x0 = (ch - h) // 2, (cw - w) // 2
    canvas[y0:y0 + h, x0:x0 + w] = im
    return canvas, (x0, y0, x0 + w, y0 + h)


def count_inside(boxes, region):
    x0, y0, x1, y1 = region
    return sum(x0 <= (b["x1"] + b["x2"]) / 2 <= x1 and y0 <= (b["y1"] + b["y2"]) / 2 <= y1 for b in boxes)


def load(mode, cand):
    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    if mode == "candidate":
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(cand)
    detector.reset()
    detector._get_model()
    if detector.model_info()["mode"] != mode:
        raise SystemExit(f"requested {mode}, active {detector.model_info()['mode']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True)
    ap.add_argument("--candidate-path", required=True)
    ap.add_argument("--scales", type=float, nargs="+", default=[1.0, 0.5, 0.33, 0.25, 0.15])
    ap.add_argument("--conf", type=float, default=0.5)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(args.images, "*.jpg")))
    reps = [paths[g[0]] for g in groups(paths)]                    # one photograph per near-duplicate group
    params = dataclasses.replace(ScanParams(), min_confidence=args.conf)
    result = {"scales": args.scales, "confidence": args.conf, "photographs": [os.path.basename(p) for p in reps], "counts": {}}
    for mode in ("legacy", "candidate"):
        load(mode, args.candidate_path)
        rows = []
        for p in reps:
            im = cv2.imread(p)
            row = {}
            for s in args.scales:
                canvas, region = on_canvas(im, s)
                row[str(s)] = count_inside(detector.detect(canvas, params), region)
            rows.append(row)
        result["counts"][mode] = rows
    summary = {m: {str(s): sum(1 for r in rows if r[str(s)] > 0) for s in args.scales} for m, rows in result["counts"].items()}
    result["photographs_with_any_detection_by_scale"] = summary
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump(result, open(args.out, "w"), indent=2)
    print(f"{len(reps)} distinct photographs; photographs with at least one detection, by scale (1.0 = original size):")
    for m, d in summary.items():
        print(" ", m, d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
