"""Stage-by-stage loss on the GEL benchmark, from the existing dumps (no inference): how many CORRECT detections does the application's own
post-processing remove?   raw/0.5 (network output, conf>=thr, NMS) -> production/0.5 (application filters + 50-box cap).

  python scripts/analyze_gel_v2_filters.py   -> docs/gel_v2/evaluation/filter_loss.json
Read-only analysis: no threshold or setting is changed."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import pio_metrics as pm  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "gel_v2", "evaluation")
res = {}
for label in ("original", "pio_v1", "gel_v2"):
    res[label] = {}
    for role in ("test", "dev"):
        d = json.load(open(os.path.join(OUT, "dumps", f"{label}_{role}.json"), encoding="utf-8"))
        raw = {r["file"]: r for r in d["runs"]["raw/0.5"]}
        prod = {r["file"]: r for r in d["runs"]["production/0.5"]}
        tp_raw = tp_prod = fp_raw = fp_prod = gt_total = over50 = 0
        lost_by_cap = 0
        sub = {"images": 0, "gt_birds": 0, "tp_raw": 0, "tp_after_app_filters": 0, "fp_raw": 0, "fp_after_app_filters": 0, "exact_count_raw": 0, "exact_count_after_app_filters": 0}
        for f, r in raw.items():
            gt = np.array(r["gt"], float).reshape(-1, 4)
            out = []
            for tag, rec in (("raw", r), ("prod", prod[f])):
                pred = np.array(rec["pred"], float).reshape(-1, 4); sc = np.array(rec["conf"], float); k = sc >= 0.5
                tp, _u, dup = pm.match(pred[k], sc[k], gt, 0.5)
                out.append((int(tp.sum()), int((~tp & ~dup).sum()), int(k.sum())))
            (a, b, n_raw), (c, e, n_prod) = out
            tp_raw += a; fp_raw += b; tp_prod += c; fp_prod += e; gt_total += len(gt)
            if 1 <= len(gt) <= 6:
                sub["images"] += 1; sub["gt_birds"] += len(gt); sub["tp_raw"] += a; sub["tp_after_app_filters"] += c; sub["fp_raw"] += b; sub["fp_after_app_filters"] += e
                sub["exact_count_raw"] += int(n_raw == len(gt)); sub["exact_count_after_app_filters"] += int(n_prod == len(gt))
            if n_raw > 50:
                over50 += 1
                lost_by_cap += max(0, a - c)
        res[label][role] = {"gt_birds": gt_total, "tp_raw": tp_raw, "tp_after_app_filters": tp_prod, "correct_detections_removed_by_filters": tp_raw - tp_prod,
                            "fp_raw": fp_raw, "fp_after_app_filters": fp_prod, "false_positives_removed_by_filters": fp_raw - fp_prod, "images_with_over_50_raw_boxes": over50,
                            "tp_lost_in_images_over_50_boxes": lost_by_cap, "images_with_1_to_6_birds": sub}
json.dump(res, open(os.path.join(OUT, "filter_loss.json"), "w"), indent=1)
for l, v in res.items():
    for role, x in v.items():
        print(l.ljust(8), role, x)
