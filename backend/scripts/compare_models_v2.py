"""Domain-aware comparison of detectors (existing / V1 / V2 ...) with the application's OWN inference, plus the pre-registered selection rule.

  python scripts/compare_models_v2.py --split val \
      --model existing=legacy --model v1=candidate:models/candidates/poultryscan_pio_yolo_v1.onnx:0.25 \
      --model v2=candidate:models/candidates/poultryscan_mixed_v2.onnx:0.25 \
      --v2-dataset datasets/prepared/poultryscan_mixed_v2 --benchmark datasets/smartphone_benchmark --out docs/pio_v2/compare_val.json

Slices (a slice with no usable data is reported as EMPTY, never silently skipped):
  pio_crops        domain A, kind crop_v1  (the V1-comparable held-out crops)
  pio_originals    domain A, kind original (crowded scenes; over-limit detection)
  side_view        domain B photographs
  app_photos       domain C verified application photographs
  smartphone       the independent benchmark, human_verified images ONLY (unverified images are refused, never scored)

The `test` split is for the final decision only: --split test requires --i-accept-final-test and refuses to run without a frozen selection rule hash.
Statistics: counts are per image; uncertainty is a bootstrap that resamples whole acquisition GROUPS (images of one scene are not independent).
Latency / RSS here are indicative (one process, several models); use scripts/benchmark_detector_resources.py for the resource gate.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import numpy as np  # noqa: E402

import pio_metrics as pm  # noqa: E402
import v2_common as v2  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIMIT = 6


# ------------------------------------------------------------------------------------------- pure statistics (unit-tested)
def group_bootstrap_ci(per_image: list[tuple[str, float]], n_boot: int = 2000, seed: int = 0, alpha: float = 0.05) -> dict:
    """per_image: (group, value) pairs. Resamples GROUPS with replacement and recomputes the image-weighted mean."""
    if not per_image:
        return {"n_images": 0, "n_groups": 0, "mean": None, "lo": None, "hi": None}
    by_group = collections.defaultdict(list)
    for g, v in per_image:
        by_group[g].append(float(v))
    keys = list(by_group)
    sums = np.array([sum(by_group[k]) for k in keys])
    cnts = np.array([len(by_group[k]) for k in keys])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(n_boot, len(keys)))
    means = sums[idx].sum(1) / cnts[idx].sum(1)
    return {"n_images": int(cnts.sum()), "n_groups": len(keys), "mean": float(sums.sum() / cnts.sum()),
            "lo": float(np.quantile(means, alpha / 2)), "hi": float(np.quantile(means, 1 - alpha / 2))}


def count_table(pairs: list[tuple[int, int]]) -> dict:
    """Per actual count 0..6 and >6: images, exact accuracy, mean predicted."""
    out = {}
    for label, sel in [(str(n), [(a, p) for a, p in pairs if a == n]) for n in range(0, LIMIT + 1)] + [(f">{LIMIT}", [(a, p) for a, p in pairs if a > LIMIT])]:
        out[label] = {"images": len(sel), "exact": (sum(a == p for a, p in sel) / len(sel)) if sel else None,
                      "mean_predicted": (sum(p for _, p in sel) / len(sel)) if sel else None}
    return out


def summarise_slice(records: list[dict], operating: float) -> dict:
    """records: {group, gt (G,4), pred (P,4), conf (P,), latency_ms}. Returns every number the report and the selection rule use."""
    if not records:
        return {"status": "EMPTY", "images": 0}
    images = [{"pred": np.asarray(r["pred"], float).reshape(-1, 4), "conf": np.asarray(r["conf"], float), "gt": np.asarray(r["gt"], float).reshape(-1, 4)} for r in records]
    pairs = [(len(r["gt"]), int((np.asarray(r["conf"]) >= operating).sum())) for r in records]
    det = pm.detection_metrics(images, operating)
    within = [(rec["group"], float(a == p)) for rec, (a, p) in zip(records, pairs) if 1 <= a <= LIMIT]
    five_six = [(rec["group"], float(a == p)) for rec, (a, p) in zip(records, pairs) if a in (5, 6)]
    one = [(rec["group"], float(a == p)) for rec, (a, p) in zip(records, pairs) if a == 1]
    pos = [(a, p) for a, p in pairs if a >= 1]
    neg = [(a, p) for a, p in pairs if a == 0]
    lat = [r["latency_ms"] for r in records]
    return {"status": "OK", "images": len(records), "groups": len({r["group"] for r in records}), "detection": det, "counting": pm.counting_metrics(pairs),
            "count_table": count_table(pairs), "over_limit": pm.over_limit_detection(pairs, LIMIT),
            "exact_1_to_6": group_bootstrap_ci(within), "exact_5_6": group_bootstrap_ci(five_six), "exact_1": group_bootstrap_ci(one),
            "zero_detection_rate_on_positive_images": (sum(p == 0 for _, p in pos) / len(pos)) if pos else None,
            "negative_images": len(neg), "negative_false_positive_rate": (sum(p > 0 for _, p in neg) / len(neg)) if neg else None,
            "latency_ms": {"median": float(np.median(lat)), "p95": float(np.percentile(lat, 95))}}


# ------------------------------------------------------------------------------------------- selection rule (pure; unit-tested)
def _get(d, *path):
    for k in path:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def apply_selection_rule(rule: dict, existing: dict, cand: dict, extra: dict | None = None) -> dict:
    """existing / cand: {slice_name: summary}. Every guard returns PASS / FAIL / NOT_EVALUABLE; NOT_EVALUABLE never counts as a pass."""
    g, extra = rule.get("guards", {}), extra or {}
    res = {}

    def cmp_not_worse(name, path, tol=0.0, higher_better=True):
        a, b = _get(cand, *path), _get(existing, *path)
        if a is None or b is None:
            res[name] = {"verdict": "NOT_EVALUABLE", "candidate": a, "existing": b}
            return
        ok = (a >= b - tol) if higher_better else (a <= b + tol)
        res[name] = {"verdict": "PASS" if ok else "FAIL", "candidate": a, "existing": b}

    sm = "smartphone"
    cmp_not_worse("smartphone_val_five_six_exact_count_not_worse", (sm, "exact_5_6", "mean"))
    cmp_not_worse("smartphone_val_one_chicken_exact_count_not_worse", (sm, "exact_1", "mean"))
    cmp_not_worse("smartphone_val_zero_detection_rate_not_worse", (sm, "zero_detection_rate_on_positive_images"),
                  tol=g.get("smartphone_val_zero_detection_rate_not_worse_than_existing_by_more_than_pct_points", 2.0) / 100, higher_better=False)
    ol = _get(cand, "pio_originals", "over_limit", "over_limit_detected")
    need = g.get("over_limit_detection_on_pio_val_originals_min", 0.95)
    res["over_limit_detection_on_pio_val_originals"] = {"verdict": "NOT_EVALUABLE" if ol is None else ("PASS" if ol >= need else "FAIL"), "candidate": ol, "required": need}
    a, b = _get(cand, sm, "count_table", f">{LIMIT}", "exact"), _get(existing, sm, "count_table", f">{LIMIT}", "exact")
    c_ol, e_ol = _get(cand, sm, "over_limit", "over_limit_detected"), _get(existing, sm, "over_limit", "over_limit_detected")
    res["over_limit_detection_on_smartphone_val_not_worse"] = {"verdict": "NOT_EVALUABLE" if c_ol is None or e_ol is None else ("PASS" if c_ol >= e_ol else "FAIL"), "candidate": c_ol, "existing": e_ol}
    ncand = [_get(cand, s, "negative_false_positive_rate") for s in (sm, "app_photos", "side_view") if _get(cand, s, "negative_false_positive_rate") is not None]
    nex = [_get(existing, s, "negative_false_positive_rate") for s in (sm, "app_photos", "side_view") if _get(existing, s, "negative_false_positive_rate") is not None]
    tol = g.get("negative_image_false_positive_rate_max_pct_points_above_existing", 2.0) / 100
    res["negative_false_positive_rate"] = ({"verdict": "NOT_EVALUABLE", "note": "no negative images in any slice"} if not ncand or not nex else
                                           {"verdict": "PASS" if max(ncand) <= max(nex) + tol else "FAIL", "candidate": max(ncand), "existing": max(nex)})
    lc = [_get(cand, s, "latency_ms", "median") for s in cand if _get(cand, s, "latency_ms", "median") is not None]
    le = [_get(existing, s, "latency_ms", "median") for s in existing if _get(existing, s, "latency_ms", "median") is not None]
    ratio = g.get("median_cpu_latency_max_ratio_vs_existing", 1.25)
    res["median_latency_ratio"] = ({"verdict": "NOT_EVALUABLE"} if not lc or not le else
                                   {"verdict": "PASS" if float(np.median(lc)) <= ratio * float(np.median(le)) else "FAIL", "candidate_ms": float(np.median(lc)), "existing_ms": float(np.median(le)), "max_ratio": ratio})
    mb = extra.get("onnx_size_mb")
    mx = g.get("onnx_file_size_max_mb", 20)
    res["onnx_file_size"] = {"verdict": "NOT_EVALUABLE" if mb is None else ("PASS" if mb <= mx else "FAIL"), "candidate_mb": mb, "max_mb": mx}
    pr = extra.get("parity_matched_fraction")
    pmin = g.get("pytorch_onnx_parity_crops_min_boxes_matched_fraction", 0.95)
    res["pytorch_onnx_parity"] = {"verdict": "NOT_EVALUABLE" if pr is None else ("PASS" if pr >= pmin else "FAIL"), "value": pr, "min": pmin}
    verdicts = [v["verdict"] for v in res.values()]
    status = "INELIGIBLE" if "FAIL" in verdicts else ("UNDETERMINED" if "NOT_EVALUABLE" in verdicts else "ELIGIBLE")
    rank = [_get(cand, sm, "exact_1_to_6", "mean"), _get(cand, sm, "exact_5_6", "mean"), _get(cand, sm, "counting", "mae"), _get(cand, "pio_crops", "counting", "exact_count_accuracy")]
    return {"eligibility": status, "guards": res, "ranking_values": {"smartphone_exact_1_6": rank[0], "smartphone_exact_5_6": rank[1], "smartphone_mae": rank[2], "pio_crops_exact": rank[3]}}


# ------------------------------------------------------------------------------------------- data access
def load_slices(args) -> dict:
    """slice name -> list of (abs_image, abs_label, group). Refuses unverified benchmark images."""
    out = collections.defaultdict(list)
    if args.v2_dataset and os.path.exists(os.path.join(args.v2_dataset, "manifest.csv")):
        for r in csv.DictReader(open(os.path.join(args.v2_dataset, "manifest.csv"), encoding="utf-8")):
            if r["split"] != args.split:
                continue
            name = {("A", "crop_v1"): "pio_crops", ("A", "original"): "pio_originals", ("B", "photo"): "side_view", ("C", "photo"): "app_photos"}.get((r["domain"], r["kind"]))
            if name:
                stem = os.path.splitext(os.path.basename(r["file"]))[0]
                out[name].append((os.path.join(args.v2_dataset, r["file"]), os.path.join(args.v2_dataset, "labels", r["split"], stem + ".txt"), r["group"]))
    if args.benchmark and os.path.exists(os.path.join(args.benchmark, "manifest.csv")):
        skipped = 0
        for r in csv.DictReader(open(os.path.join(args.benchmark, "manifest.csv"), encoding="utf-8")):
            if r["split"] != args.split:
                continue
            if r["verification"] != "human_verified":
                skipped += 1                                                        # never scored: unverified images are not ground truth
                continue
            stem = os.path.splitext(os.path.basename(r["file"]))[0]
            out["smartphone"].append((os.path.join(args.benchmark, r["file"]), os.path.join(args.benchmark, "labels", stem + ".txt"), r["group"]))
        out["_smartphone_unverified_skipped"] = skipped
    return out


def activate(spec: str):
    """label=legacy | label=candidate:PATH[:CONF]  -> (label, mode, path, conf)"""
    label, rest = spec.split("=", 1)
    parts = rest.split(":")
    if parts[0] == "legacy":
        return label, "legacy", "", None
    if parts[0] == "candidate" and len(parts) >= 2:
        return label, "candidate", os.path.abspath(parts[1]), (float(parts[2]) if len(parts) > 2 else None)
    raise SystemExit(f"bad --model {spec!r}")


def run_model(label, mode, path, conf, slices, floor):
    import cv2
    from scan_cv import detector
    from scan_cv.config import ScanParams
    import evaluate_pio_detector as ev
    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ["CHICKEN_DETECTOR_MODEL"] = mode
    if mode == "candidate":
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = path
    detector.reset()
    detector._get_model()
    info = detector.model_info(True)
    if info["mode"] != mode:
        raise SystemExit(f"{label}: requested {mode} but the active detector is {info['mode']}: refusing to produce misleading numbers")
    operating = conf if conf is not None else ScanParams().min_confidence
    params = ev.params_for("production", floor)
    results = {}
    for name, items in slices.items():
        if name.startswith("_"):
            continue
        recs = []
        for img_path, lab_path, group in items:
            im = cv2.imread(img_path, cv2.IMREAD_COLOR)
            h, w = im.shape[:2]
            gt = ev.load_gt(lab_path, w, h) if os.path.exists(lab_path) else np.zeros((0, 4))
            t0 = time.perf_counter()
            boxes = detector.detect(im, params)
            lat = (time.perf_counter() - t0) * 1000
            recs.append({"group": group, "gt": gt, "pred": [[b["x1"], b["y1"], b["x2"], b["y2"]] for b in boxes], "conf": [b["confidence"] for b in boxes], "latency_ms": lat})
        results[name] = summarise_slice(recs, operating)
    return {"label": label, "model": {k: info.get(k) for k in ("mode", "path", "sha256")}, "operating_confidence": operating, "slices": results}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", action="append", required=True, help="label=legacy | label=candidate:PATH[:CONF]; the FIRST model is the baseline for the selection rule")
    ap.add_argument("--split", default="val", choices=["val", "test"])
    ap.add_argument("--v2-dataset", default=os.path.join(BACKEND, "datasets", "prepared", "poultryscan_mixed_v2"))
    ap.add_argument("--benchmark", default=os.path.join(BACKEND, "datasets", "smartphone_benchmark"))
    ap.add_argument("--rule", default=os.path.join(BACKEND, "training", "pio_v2", "selection_rule.yaml"))
    ap.add_argument("--expected-rule-sha256", default="", help="required with --split test: the hash recorded when the rule was frozen")
    ap.add_argument("--i-accept-final-test", action="store_true")
    ap.add_argument("--parity-report", default="", help="verify_onnx_parity.py JSON for the candidate (optional)")
    ap.add_argument("--floor", type=float, default=0.01)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    rule_sha = hashlib.sha256(open(args.rule, "rb").read()).hexdigest()
    if args.split == "test" and not (args.i_accept_final_test and args.expected_rule_sha256 == rule_sha):
        raise SystemExit("Refusing the TEST split: pass --i-accept-final-test and --expected-rule-sha256 <hash of the frozen selection rule> (current hash: %s)." % rule_sha)
    import yaml
    rule = yaml.safe_load(open(args.rule, encoding="utf-8"))
    slices = load_slices(args)
    report = {"split": args.split, "selection_rule_sha256": rule_sha, "slice_sizes": {k: (len(v) if isinstance(v, list) else v) for k, v in slices.items()},
              "note_resources": "latency/RSS are indicative; use benchmark_detector_resources.py for the resource gate", "models": []}
    for spec in args.model:
        report["models"].append(run_model(*activate(spec), slices, args.floor))
    base = report["models"][0]["slices"]
    report["selection"] = {}
    for m in report["models"][1:]:
        extra = {}
        path = next((os.path.abspath(s.split("=", 1)[1].split(":")[1]) for s in args.model if s.startswith(m["label"] + "=candidate")), "")
        if path and os.path.exists(path):
            extra["onnx_size_mb"] = os.path.getsize(path) / 1048576
        if args.parity_report and os.path.exists(args.parity_report):
            pr = json.load(open(args.parity_report))
            extra["parity_matched_fraction"] = pr.get("matched_fraction") or pr.get("box_match_fraction")
        report["selection"][m["label"]] = apply_selection_rule(rule, base, m["slices"], extra)
    text = json.dumps(report, indent=2, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    if args.out:
        v2.write_json(args.out, json.loads(text))
    print(text if not args.out else json.dumps({m["label"]: report["selection"].get(m["label"], {}).get("eligibility", "baseline") for m in report["models"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
