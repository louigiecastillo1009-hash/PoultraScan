"""Before/after check of weak-candidate verification on IDENTICAL images (offline, no network, no provider quota).

Both numbers come from ONE run of the real verified pipeline with the providers stubbed as unavailable (so only the on-device
classifier can verify anything): `before` = the verified detections without the weak-candidate additions, `after` = with them.
That is exactly the behaviour difference, because the additions are a purely additive last step.

Images: the hand-labelled recognition set (research_local/recognition_eval/labels.json). The labels are counts written by one
person looking at each photo: NOT an independent annotator, NO boxes, so everything below is a COUNT-LEVEL approximation
(matched = min(detected, labelled)), never box-level precision/recall. Equipment, humans and empty scenes are the control
for false additions. The set was inspected repeatedly in earlier tasks, so it is not fresh independent validation.

Acceptance criteria fixed BEFORE running (see docs/DETECTION_AND_ASSESSMENT_RELIABILITY.md):
  A1  zero weak additions on photos labelled 0 chickens (equipment, humans, empty scenes, non-chicken objects)
  A2  images whose verified count goes ABOVE the labelled count: at most +1 versus before
  A3  exact-count agreement does not decrease
  A4  extra classifier calls <= weak_verify_max per scan (bounded by construction; reported)

Photos whose label is null (the labeller was unsure) are run but excluded from every count statistic.

Usage (from backend/):  python scripts/evaluate_weak_verification.py [--limit N] [--shard I/N] --out rows.json
                        python scripts/evaluate_weak_verification.py --summarize rows1.json rows2.json ...
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scan_cv import pipeline  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "research_local", "recognition_eval")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", default="")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--summarize", nargs="*")
    args = ap.parse_args()
    if args.summarize:
        rows = [r for f in args.summarize for r in json.load(open(f, encoding="utf-8"))["rows"]]
        return summarize(rows)
    labels = json.load(open(os.path.join(ROOT, "labels.json"), encoding="utf-8"))
    i0, n0 = (int(x) for x in args.shard.split("/"))
    names = sorted(labels)[: args.limit or None][i0::n0]
    params = load_params()
    rows = []
    for i, name in enumerate(names, 1):
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        try:
            prep = prepare_image(open(path, "rb").read())
            t0 = time.perf_counter()
            r = pipeline.analyze(prep, "multiple", params=params, verifier=lambda b: None,
                                 object_verifier=lambda img, prompt, parse: None)
            dt = time.perf_counter() - t0
        except Exception as exc:  # noqa: BLE001
            rows.append({"image": name, "error": str(exc)[:80]})
            continue
        wv = ((r.get("count_audit") or {}).get("weak_verification")) or {}
        after = r["total_detected"]
        added = int(wv.get("verified", 0))
        rows.append({"image": name, "category": name.split("/")[0], "label": labels[name]["chickens"], "before": after - added,
                     "after": after, "added": added, "weak_examined": wv.get("examined", 0), "weak_not_verified": wv.get("not_verified", 0),
                     "candidates": wv.get("candidates", []), "seconds": round(dt, 2)})
        if i % 20 == 0:
            print(f"  {i}/{len(names)}", flush=True)
    if args.out:
        json.dump({"rows": rows}, open(args.out, "w", encoding="utf-8"), indent=1, default=str)
    summarize(rows)


def summarize(rows) -> None:
    ok = [r for r in rows if "error" not in r and r["label"] is not None]

    def stats(subset, key):
        exact = sum(r[key] == r["label"] for r in subset)
        over = sum(r[key] > r["label"] for r in subset)
        matched = sum(min(r[key], r["label"]) for r in subset)
        return {"exact": exact, "over_count": over, "matched": matched, "detected": sum(r[key] for r in subset),
                "labelled": sum(r["label"] for r in subset)}

    by_cat = defaultdict(list)
    for r in ok:
        by_cat[r["category"]].append(r)
    summary = {"images": len(ok), "excluded_or_errors": len(rows) - len(ok),
               "before": stats(ok, "before"), "after": stats(ok, "after"),
               "images_with_additions": sum(r["added"] > 0 for r in ok),
               "additions_total": sum(r["added"] for r in ok),
               "additions_on_zero_label_images": sum(r["added"] for r in ok if r["label"] == 0),
               "weak_examined_total": sum(r["weak_examined"] for r in ok),
               "max_weak_examined_per_scan": max((r["weak_examined"] for r in ok), default=0),
               "mean_seconds": round(sum(r["seconds"] for r in ok) / max(1, len(ok)), 2),
               "by_category": {c: {"images": len(v), "before": stats(v, "before"), "after": stats(v, "after"),
                                   "additions": sum(r["added"] for r in v)} for c, v in sorted(by_cat.items())}}
    print(json.dumps(summary, indent=1))
    print("\nIMAGES WITH ADDITIONS:")
    for r in ok:
        if r["added"]:
            print(" ", r["image"], "label", r["label"], "before", r["before"], "after", r["after"],
                  [(c["detector_confidence"], c["classifier"]) for c in r["candidates"]])


if __name__ == "__main__":
    main()
