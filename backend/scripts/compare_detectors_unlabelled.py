"""Qualitative disagreement check of the existing and candidate detectors on photographs WITHOUT independent ground truth.

This is NOT an accuracy evaluation. It lists where the two detectors disagree so a human reviewer can look at those photographs,
and (optionally) prints how each detector compares with `scripts/detection_labels_sample.json`, whose counts were set by an AI
reading the pictures (not independent). Real smartphone validation needs independently counted photographs.

  python scripts/compare_detectors_unlabelled.py --images static/debug_uploads --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx \
      --out docs/pio/unlabelled_disagreement.json --render datasets/prepared/unlabelled_disagreement
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402

from scan_cv import detector  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402
from visual_compare_detectors import draw, label  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def run(mode, cand, paths):
    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    if mode == "candidate":
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(cand)
    detector.reset()
    detector._get_model()
    if detector.model_info()["mode"] != mode:
        raise SystemExit(f"requested {mode} but active is {detector.model_info()['mode']}")
    out = {}
    for p in paths:
        boxes = detector.detect(cv2.imread(p), ScanParams())
        out[os.path.basename(p)] = [[b["x1"], b["y1"], b["x2"], b["y2"], b["confidence"]] for b in boxes]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True)
    ap.add_argument("--candidate-path", required=True)
    ap.add_argument("--labels", default=os.path.join(BACKEND, "scripts", "detection_labels_sample.json"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--render", default="")
    args = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(args.images, "*.jpg")) + glob.glob(os.path.join(args.images, "*.png")))
    old, new = run("legacy", "", paths), run("candidate", args.candidate_path, paths)
    ai = {r["file"]: r["chickens"] for r in json.load(open(args.labels))} if os.path.exists(args.labels) else {}
    rows = [{"file": k, "existing": len(old[k]), "candidate": len(new[k]), "ai_label_not_independent": ai.get(k)} for k in old]
    disagree = [r for r in rows if r["existing"] != r["candidate"]]
    summary = {"images": len(rows), "same_count": len(rows) - len(disagree), "disagree": len(disagree),
               "candidate_more": sum(r["candidate"] > r["existing"] for r in rows), "candidate_fewer": sum(r["candidate"] < r["existing"] for r in rows),
               "over_limit": {"existing": sum(r["existing"] > 6 for r in rows), "candidate": sum(r["candidate"] > 6 for r in rows)},
               "zero_detections": {"existing": sum(r["existing"] == 0 for r in rows), "candidate": sum(r["candidate"] == 0 for r in rows)},
               "vs_ai_labels_NOT_INDEPENDENT": {"images": len(ai), "existing_exact": sum(r["existing"] == r["ai_label_not_independent"] for r in rows if r["ai_label_not_independent"] is not None),
                                                "candidate_exact": sum(r["candidate"] == r["ai_label_not_independent"] for r in rows if r["ai_label_not_independent"] is not None)}}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump({"purpose": "qualitative disagreement check, not accuracy", "summary": summary, "rows": rows}, open(args.out, "w"), indent=2)
    if args.render:
        os.makedirs(args.render, exist_ok=True)
        for r in disagree[:30]:
            im = cv2.imread(os.path.join(args.images, r["file"]))
            sc = min(1.0, 420 / im.shape[0])
            panels = [label(draw(im, [b[:4] for b in old[r["file"]]], (50, 50, 220), 3), f"existing: {r['existing']}", (40, 40, 190)),
                      label(draw(im, [b[:4] for b in new[r["file"]]], (220, 130, 40), 3), f"custom PIO: {r['candidate']}", (190, 100, 30))]
            if sc < 1:
                panels = [cv2.resize(p, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) for p in panels]
            cv2.imwrite(os.path.join(args.render, r["file"]), cv2.hconcat(panels))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
