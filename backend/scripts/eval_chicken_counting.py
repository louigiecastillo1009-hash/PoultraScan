"""Measure single-scan counting before/after the verified-count service on labelled photos.

    python scripts/eval_chicken_counting.py [--secondary]

Inputs (private, git-ignored): research_local/recognition_eval/labels.json (true counts) and, optionally, your own
chicken-on-scale photos (counted as ONE chicken each by visual inspection - edit OWN_TRUTH below if you disagree).
BEFORE = detector boxes after the previous single-scan rule (drop sub-0.55 boxes beside a confident one).
AFTER  = scan_cv.counting.resolve. With --secondary, ambiguous photos are also sent to the dedicated vision key
(one request per ambiguous photo, cached in results/count_eval_cache.json); without it, ambiguity stays UNCERTAIN.
Single-scan outcomes: ACCEPT (exactly one verified chicken) | MULTIPLE | UNCERTAIN | NONE.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(BACKEND, ".env"))

from scan_cv import counting, pipeline  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.detector import detect  # noqa: E402
from services import research_dataset as rd  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402


def outcome(n_verified: int, state: str) -> str:
    if n_verified == 0:
        return "NONE"
    if state == "UNCERTAIN":
        return "UNCERTAIN"
    return "ACCEPT" if n_verified == 1 else "MULTIPLE"


def collect(eval_dir: str, own_dir: str | None):
    items = []
    labels_path = os.path.join(eval_dir, "labels.json")
    if os.path.isfile(labels_path):
        for rel, v in json.load(open(labels_path, encoding="utf-8")).items():
            if v.get("chickens") is not None:
                items.append((f"eval/{rel}", os.path.join(eval_dir, rel), int(v["chickens"])))
    if own_dir and os.path.isdir(own_dir):
        for entry in rd.unique(rd.discover(own_dir)):
            items.append((f"own/{entry['sample_id']}", os.path.join(own_dir, entry["filename"]), 1))   # one chicken each
    return items


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--eval-dir", default=os.path.join(BACKEND, "research_local", "recognition_eval"))
    ap.add_argument("--own-dir", default=os.path.join(BACKEND, "dataset"))
    ap.add_argument("--secondary", action="store_true", help="resolve ambiguity with the dedicated vision key")
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight", "results"))
    args = ap.parse_args(argv)
    params = load_params()
    cache_path = os.path.join(args.out, "count_eval_cache.json")
    cache = json.load(open(cache_path)) if os.path.isfile(cache_path) else {}
    requests = {"n": 0}

    def checker_for(data):
        def run(_bytes):
            if not args.secondary:
                return None
            key = hashlib.sha256(data).hexdigest()[:16]
            if key not in cache:
                from ai import chicken_count
                os.environ["DUAL_VISION_ENABLED"] = "true"
                requests["n"] += 1
                cache[key] = chicken_count.ask_secondary(data)
            n = cache[key]
            return {"count": n, "sources": ["secondary"] if n is not None else [], "agree": None}
        return run

    rows = []
    for name, path, truth in collect(args.eval_dir, args.own_dir):
        try:
            data = prepare_image(open(path, "rb").read())
        except Exception:  # noqa: BLE001
            continue
        image = rd.decode(data)
        boxes = detect(image, params)
        before_boxes, _ = pipeline.drop_weak_when_confident(boxes, params)
        t0 = time.time()
        after_boxes, info = counting.resolve(*(image, before_boxes, params), single=True,
                                             checker=checker_for(data), image_bytes=data)
        rows.append({"name": name, "truth": truth, "before": outcome(len(before_boxes), "CLEAR"),
                     "after": outcome(len(after_boxes), info["state"]), "n_before": len(before_boxes),
                     "n_after": len(after_boxes), "ambiguous": len(info["ambiguous"]), "dropped": len(info["dropped"]),
                     "resolve_ms": round((time.time() - t0) * 1000)})
    os.makedirs(args.out, exist_ok=True)
    json.dump(cache, open(cache_path, "w"))

    def stats(key):
        one = [r for r in rows if r["truth"] == 1]
        many = [r for r in rows if r["truth"] >= 2]
        return {"single_accept_rate": sum(r[key] == "ACCEPT" for r in one) / len(one),
                "false_rejection_rate": sum(r[key] != "ACCEPT" for r in one) / len(one),
                "rejected_as_multiple": sum(r[key] == "MULTIPLE" for r in one),
                "rejected_as_uncertain": sum(r[key] == "UNCERTAIN" for r in one),
                "missed_single": sum(r[key] == "NONE" for r in one),
                "false_acceptance_rate": sum(r[key] == "ACCEPT" for r in many) / len(many),
                "multi_exact_count": sum(r["n_" + ("before" if key == "before" else "after")] == r["truth"] and r[key] == "MULTIPLE" for r in many) / len(many),
                "n_single": len(one), "n_multi": len(many)}
    summary = {"before": stats("before"), "after": stats("after"), "secondary_requests": requests["n"],
               "mean_resolve_ms": sum(r["resolve_ms"] for r in rows) / max(1, len(rows)),
               "ambiguous_photos": sum(1 for r in rows if r["ambiguous"]), "mode": "with secondary vision" if args.secondary else "local only"}
    json.dump({"summary": summary, "rows": rows}, open(os.path.join(args.out, "count_eval.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))
    for r in rows:
        if r["before"] != r["after"] and r["truth"] >= 1:
            print(f"  changed {r['name']}: truth {r['truth']} {r['before']} -> {r['after']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
