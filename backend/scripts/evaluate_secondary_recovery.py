"""Offline evaluation of the DOWNSTREAM half of secondary-vision recovery (no provider request, no quota).

Real components: the loaded YOLO detector, targeted crops, the on-device chicken classifier, duplicate resolution, the pipeline.
Simulated component: the vision model's proposals. They are built from hand-drawn reference boxes (see
research_local/regression_photos/*.annotation.json, evaluation-only, drawn by eye by the assistant, NOT an independent annotator),
optionally jittered, plus deliberate false proposals on equipment. So this measures "given a good (or bad) proposal, what does the
pipeline do with it", NOT whether a real vision model can produce good proposals. That needs the authorised live run.

Providers are stubbed unavailable, so identity verification is the on-device classifier only (the provider chain that production
also uses is NOT exercised here). Treat the numbers as a lower bound on verification and an unknown for the chain.

Usage (from backend/):  python scripts/evaluate_secondary_recovery.py [--jitter 0.06] [--out FILE.json]
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scan_cv import pipeline, secondary_vision as SV  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.counting import overlap  # noqa: E402
from scan_cv.quality import decode_image  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

PHOTOS = "research_local/regression_photos/"
SETS = [("six_chicken_957152035.jpg", "six_chicken.annotation.json"),
        ("five_topdown_edge_958207255.jpg", "five_topdown.annotation.json"),
        ("three_chicken_IMG_20261215_152049.jpg", "three_chicken.annotation.json")]


def box_of(a):
    return {"x1": a[0], "y1": a[1], "x2": a[2], "y2": a[3]}


def jitter(b, frac, rng, w, h):
    bw, bh = b["x2"] - b["x1"], b["y2"] - b["y1"]
    j = lambda size: rng.uniform(-frac, frac) * size  # noqa: E731
    return {"x1": max(0, b["x1"] + j(bw)), "y1": max(0, b["y1"] + j(bh)), "x2": min(w, b["x2"] + j(bw)), "y2": min(h, b["y2"] + j(bh))}


def score(dets, refs, non):
    """Greedy one-to-one match at IoU >= 0.5. Returns (tp, fp_on_equipment, fp_other, missed_names)."""
    left, tp = dict(refs), 0
    fp_eq = fp_other = 0
    for d in dets:
        best = max(left.items(), key=lambda kv: overlap(d, kv[1])[0], default=None)
        if best and overlap(d, best[1])[0] >= 0.5:
            tp += 1
            left.pop(best[0])
        elif any(overlap(d, n)[0] >= 0.3 for n in non.values()):
            fp_eq += 1
        else:
            fp_other += 1
    return tp, fp_eq, fp_other, sorted(left)


def run(jpeg, params, proposals, mode="always"):
    def loc(image, known):
        parsed = SV.Parsed(visible_count=None, scene_uncertain=False,
                           proposals=[SV.Proposal(f"secondary_{i}", p, "mostly_visible", []) for i, p in enumerate(proposals, 1)])
        return SV.Localization("ok", parsed=parsed, usage={"requests": 1})
    t = time.perf_counter()
    r = pipeline.analyze(jpeg, "multiple", params=params, verifier=lambda b: None, object_verifier=lambda *a: None,
                         secondary_localizer=loc if proposals is not None else None, secondary_mode=mode)
    return r, time.perf_counter() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jitter", type=float, default=0.06)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--out", default="research_local/diagnostics/secondary_recovery_offline.json")
    a = ap.parse_args()
    base = load_params()
    results = []
    for photo, ann_name in SETS:
        ann = json.load(open(PHOTOS + ann_name, encoding="utf-8"))
        jpeg = prepare_image(open(PHOTOS + photo, "rb").read())
        h, w = decode_image(jpeg).shape[:2]
        refs = {k: box_of(v) for k, v in ann["chickens"].items()}
        non = {k: box_of(v) for k, v in ann.get("non_chickens", {}).items()}
        # In the annotation file, three_chicken boxes are in ORIGINAL pixels of a 3072x4096 photo: rescale to the analysed image.
        if "image_size_original" in ann:
            sx, sy = w / ann["image_size_original"][0], h / ann["image_size_original"][1]
            refs = {k: {"x1": v["x1"] * sx, "y1": v["y1"] * sy, "x2": v["x2"] * sx, "y2": v["y2"] * sy} for k, v in refs.items()}
        row = {"photo": photo, "reference_chickens": len(refs), "analysed_size": [w, h]}
        r0, t0 = run(jpeg, base, None)
        det0 = [{"x1": d["bounding_box"]["x"], "y1": d["bounding_box"]["y"], "x2": d["bounding_box"]["x"] + d["bounding_box"]["width"],
                 "y2": d["bounding_box"]["y"] + d["bounding_box"]["height"]} for d in r0["detections"]]
        tp0, fe0, fo0, missed0 = score(det0, refs, non)
        row["baseline"] = {"detected": len(det0), "tp": tp0, "fp_equipment": fe0, "fp_other": fo0, "missed": missed0, "seconds": round(t0, 2)}
        # proposals: every reference chicken the baseline missed (what a perfect locator would report), jittered
        matched = {k for k, v in refs.items() if any(overlap(d, v)[0] >= 0.5 for d in det0)}
        tta_on = dataclasses.replace(base, tta_enabled=True)
        arms = {"TTA_only": (tta_on, False), "A_targeted_yolo": (base, True),
                "A+B_vision_only(experimental)": (dataclasses.replace(base, secondary_vision_only=True), True),
                "TTA+A": (tta_on, True), "TTA+A+B": (dataclasses.replace(tta_on, secondary_vision_only=True), True)}
        for arm, (params, use_proposals) in arms.items():
            tps, fps_eq, fps_other, counts, secs, added, dup_added = [], [], [], [], [], [], []
            per_chicken = {k: 0 for k in refs if k not in matched}
            for seed in range(a.seeds):
                rng = random.Random(seed)
                good = [jitter(refs[k], a.jitter, rng, w, h) for k in refs if k not in matched]
                bad = [jitter(v, 0.03, rng, w, h) for v in non.values()]            # equipment proposed by a bad model
                dup = [jitter(refs[k], 0.03, rng, w, h) for k in matched]            # already-detected chickens proposed again
                r, t = run(jpeg, params, (good + bad + dup) if use_proposals else None)
                dets = [{"x1": d["bounding_box"]["x"], "y1": d["bounding_box"]["y"], "x2": d["bounding_box"]["x"] + d["bounding_box"]["width"],
                         "y2": d["bounding_box"]["y"] + d["bounding_box"]["height"]} for d in r["detections"]]
                tp, fe, fo, missed = score(dets, refs, non)
                for k in per_chicken:
                    per_chicken[k] += k not in missed
                tps.append(tp); fps_eq.append(fe); fps_other.append(fo); counts.append(len(dets)); secs.append(t)
                added.append((r["count_audit"]["secondary_vision"] or {}).get("added", 0))
                dup_added.append(len(dets) - len(set(map(lambda d: (round(d["x1"] / 40), round(d["y1"] / 40)), dets))))
            n = a.seeds
            row[arm] = {"detected_mean": sum(counts) / n, "tp_mean": sum(tps) / n, "fp_equipment_max": max(fps_eq),
                        "fp_other_max": max(fps_other), "added_mean": sum(added) / n,
                        "recovered_per_missed_chicken(of seeds)": per_chicken, "seconds_mean": round(sum(secs) / n, 2),
                        "possible_duplicate_boxes_max": max(dup_added)}
        results.append(row)
        print(json.dumps(row, indent=1))
    json.dump({"note": "SIMULATED proposals from hand-drawn reference boxes; verification = on-device classifier only; providers stubbed",
               "jitter": a.jitter, "results": results}, open(a.out, "w", encoding="utf-8"), indent=1)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
