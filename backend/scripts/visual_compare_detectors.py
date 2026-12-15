"""Side-by-side evidence images: ground truth | existing detector | candidate, from two --dump files of evaluate_pio_detector.py.

Selection is rule-based and seeded, not hand-picked, and deliberately includes the candidate's failures:
  * N seeded random 1-6 chicken crops for every actual count (1..6)
  * the crops where the candidate is WORSE than the existing detector (|count error| larger)
  * the crops where BOTH are wrong by >= 2
  * crowded originals (more than 6 chickens): seeded sample
Output goes to a git-ignored folder (the images are PIO photographs; see the dataset licence in docs/PIO_MODEL_CARD.md).

  python scripts/visual_compare_detectors.py --base <dump> --cand <dump> --split test --out datasets/prepared/visual_comparison
"""
import argparse
import json
import os
import random
import sys

import cv2
import numpy as np

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GT_C, OLD_C, NEW_C = (60, 170, 60), (50, 50, 220), (220, 130, 40)       # BGR: green, red, blue


def draw(im, boxes, colour, thick):
    out = im.copy()
    for b in boxes:
        x1, y1, x2, y2 = [int(round(v)) for v in b]
        cv2.rectangle(out, (x1, y1), (x2, y2), colour, thick)
    return out


def label(im, text, colour):
    bar = np.full((34, im.shape[1], 3), 245, np.uint8)
    cv2.putText(bar, text, (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2, cv2.LINE_AA)
    return np.vstack([bar, im])


def tile(path, rec_b, rec_c, max_h):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    scale = min(1.0, max_h / im.shape[0])
    thick = max(1, int(round(2 / max(scale, 0.3))))
    panels = [label(draw(im, rec_b["gt"], GT_C, thick), f"ground truth: {len(rec_b['gt'])}", (40, 120, 40)),
              label(draw(im, rec_b["pred"], OLD_C, thick), f"existing detector: {len(rec_b['pred'])}", (40, 40, 190)),
              label(draw(im, rec_c["pred"], NEW_C, thick), f"custom PIO detector: {len(rec_c['pred'])}", (190, 100, 30))]
    if scale < 1:
        panels = [cv2.resize(p, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) for p in panels]
    return np.hstack(panels)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--split", default="test")
    ap.add_argument("--dataset", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "prepared", "visual_comparison"))
    ap.add_argument("--per-count", type=int, default=2)
    ap.add_argument("--worse", type=int, default=6)
    ap.add_argument("--both-fail", type=int, default=4)
    ap.add_argument("--crowded", type=int, default=3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-height", type=int, default=420)
    args = ap.parse_args()
    base, cand = json.load(open(args.base)), json.load(open(args.cand))
    if base["records"].keys() != cand["records"].keys():
        print("dump files cover different subsets", file=sys.stderr)
        return 2
    crops_b = base["records"]["crops/production"]
    crops_c = cand["records"]["crops/production"]
    err = lambda rec: abs(len(rec["pred"]) - len(rec["gt"]))  # noqa: E731
    rnd = random.Random(args.seed)
    picks = []                                                     # (category, index)
    for n in range(1, 7):
        idx = [i for i, r in enumerate(crops_b) if len(r["gt"]) == n]
        picks += [(f"count{n}", i) for i in rnd.sample(idx, min(args.per_count, len(idx)))]
    worse = sorted([i for i in range(len(crops_b)) if err(crops_c[i]) > err(crops_b[i])], key=lambda i: -(err(crops_c[i]) - err(crops_b[i])))
    picks += [("candidate_worse", i) for i in worse[: args.worse]]
    both = sorted([i for i in range(len(crops_b)) if err(crops_b[i]) >= 2 and err(crops_c[i]) >= 2], key=lambda i: -(err(crops_b[i]) + err(crops_c[i])))
    picks += [("both_fail", i) for i in both[: args.both_fail]]
    summary = {"split": args.split, "candidate_worse_total": len(worse), "both_fail_total": len(both), "images": []}
    os.makedirs(args.out, exist_ok=True)
    for cat, i in picks:
        rb, rc = crops_b[i], crops_c[i]
        img = tile(os.path.join(args.dataset, rb["file"]), rb, rc, args.max_height)
        name = f"{cat}__{os.path.basename(rb['file'])}"
        cv2.imwrite(os.path.join(args.out, name), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        summary["images"].append({"file": name, "category": cat, "actual": len(rb["gt"]), "existing": len(rb["pred"]), "candidate": len(rc["pred"])})
    # crowded originals: 'raw' mode shows the network output (the production cap of 50 would hide the over-limit scene)
    key = "originals/raw"
    if key in base["records"]:
        ob, oc = base["records"][key], cand["records"][key]
        for i in rnd.sample(range(len(ob)), min(args.crowded, len(ob))):
            img = tile(os.path.join(args.dataset, ob[i]["file"]), ob[i], oc[i], 600)
            name = f"crowded_over_limit__{os.path.basename(ob[i]['file'])}"
            cv2.imwrite(os.path.join(args.out, name), img, [cv2.IMWRITE_JPEG_QUALITY, 85])
            summary["images"].append({"file": name, "category": "crowded_over_limit", "actual": len(ob[i]["gt"]), "existing": len(ob[i]["pred"]), "candidate": len(oc[i]["pred"])})
    json.dump(summary, open(os.path.join(args.out, "index.json"), "w"), indent=2)
    print(f"wrote {len(summary['images'])} comparison images to {args.out}; candidate worse on {len(worse)} crops, both fail on {len(both)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
