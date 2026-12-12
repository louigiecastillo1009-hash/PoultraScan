"""Benchmark every weight-prediction configuration on the same chickens, fairly and without leakage.

    python scripts/benchmark_weight_models.py [--out datasets/chicken_weight] [--live] [--include-pending]

OFFLINE configurations (always run; need no provider): mean / median baselines, linear and ridge regression on
chicken-mask features, geometric and depth-assisted regression. Validation is leave-one-chicken-out.

LIVE configurations (only with --live): primary-vision baseline, feature-assisted, depth-assisted, and the dual-vision
verifier. Each live estimate sees ONLY the chicken-masked crop (scale and background greyed out) plus chicken-only
features - never the label, the scale display or its price. Their outcomes are kept apart:
    OK             a valid prediction was produced
    UNAVAILABLE    provider/key/quota/model unavailable: NOT a failed prediction, excluded from error metrics
    FAILED         the provider answered but the output was invalid
    NOT_APPLICABLE the configuration's inputs do not exist for this chicken (e.g. no depth features)
    PENDING        live comparison not requested (run with --live) - never reported as a result
Coverage = OK / eligible chickens. Metrics use OK rows only and always show n, so a small n is visible.
Nothing is approved or activated by this script.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(BACKEND, ".env"))   # provider keys for --live (never printed)

from services import eval_metrics  # noqa: E402
from services import research_regression as rr  # noqa: E402

UNAVAILABLE_REASONS = {"no_provider_available", "auth", "payment", "quota", "quota_daily", "capacity", "timeout",
                       "unavailable", "budget_exhausted", "model_unavailable", "disabled", "unsupported"}
OFFLINE = {
    "baseline_mean": ([], "mean"), "baseline_median": ([], "median"),
    "linear_area": (["mask_area_frac"], "linear"), "ridge_area": (["mask_area_frac"], "ridge"),
    "geometric_area_aspect": (["mask_area_frac", "mask_aspect"], "linear"),
    "geometric_area_aspect_ridge": (["mask_area_frac", "mask_aspect"], "ridge"),
    "depth_assisted_ridge": (["mask_area_frac", "depth_separation"], "ridge"),
}
TEXT_COLUMNS = ("id", "group_id", "label_source")
NON_FEATURE_COLUMNS = ("id", "group_id", "actual_kg", "label_source", "ai_estimate_kg")   # identifiers / label / comparison only
LIVE = ("primary_vision_baseline", "feature_assisted_vision", "depth_assisted_vision")
SYSTEM = ("You estimate the live weight of one broiler chicken from a photo of the bird only. Reply with JSON only: "
          '{"weight_kg": <number>, "confidence": <0-1>}. If you cannot judge, reply {"weight_kg": null}.')


def build_prompt(config: str, features: dict) -> str:
    """The text a live estimator sees. Chicken-only facts; never the label, scale, or price."""
    text = "Estimate this chicken's weight in kilograms."
    if config in ("feature_assisted_vision", "depth_assisted_vision"):
        text += (f" Software outline facts (relative to this photo, not centimetres): the bird covers "
                 f"{features['mask_area_frac'] * 100:.1f}% of the frame and its outline is {features['mask_aspect']:.2f}x longer than wide.")
    if config == "depth_assisted_vision" and features.get("depth_separation") is not None:
        text += (f" Relative depth (not distance): the bird stands out from its surroundings by "
                 f"{features['depth_separation']:.2f} on a 0 to 1 range.")
    return text


def assert_prompt_leak_free(prompt: str, label_kg: float):
    """Fail loudly if the prompt states the target weight (as a weight) or mentions the scale/prices.

    A feature that merely happens to equal the label numerically (e.g. an aspect ratio of 1.25 for a 1.25 kg bird) is
    not a leak; only the label presented as a weight is.
    """
    spellings = {f"{label_kg:.3f}", f"{label_kg:.2f}", f"{label_kg:.1f}", f"{int(round(label_kg * 1000))}"}
    for d in spellings:
        if re.search(rf"(?<![\d.]){re.escape(d)}\s*(kg|kilo|grams?|g)(?![a-z])", prompt.lower()):
            raise AssertionError("prompt states the target weight (leakage)")
    if any(w in prompt.lower() for w in ("scale", "unit price", "total price", "display", "weighs", "reading")):
        raise AssertionError("prompt mentions the weighing scale (leakage)")


def _validate(value):
    if not isinstance(value, dict):
        raise ValueError("not an object")
    w = value.get("weight_kg")
    if w is None:
        raise ValueError("model declined")
    w = float(w)
    if not (0.1 <= w <= 15) or math.isnan(w):
        raise ValueError("implausible weight")
    return w


def default_live_estimator():
    """Returns fn(config, prompt, image_bytes) -> {'status','kg','provider','model','reason'} using the real orchestrator."""
    from ai.orchestrator import ScanBudget, get_orchestrator
    orch = get_orchestrator()

    def run(config, prompt, image):
        if not orch.can_run("advanced_analysis", vision=True):
            return {"status": "UNAVAILABLE", "reason": "no_provider_available"}
        res = orch.run_json("advanced_analysis", system=SYSTEM, user=prompt, validate=_validate,
                            budget=ScanBudget(orch.settings), images=[image])
        if res.ok:
            return {"status": "OK", "kg": res.value, "provider": res.provider, "model": res.model}
        status = "UNAVAILABLE" if res.reason in UNAVAILABLE_REASONS else "FAILED"
        return {"status": status, "reason": res.reason}
    return run


def run_live(rows, crops_dir, estimator, configs=LIVE):
    """{config: {sample_id: outcome}}. Skips a configuration per chicken when its inputs do not exist."""
    out = {c: {} for c in configs}
    for row in rows:
        path = os.path.join(crops_dir, f"{row['id'].removeprefix('rs')}.jpg")
        for config in configs:
            if row.get("mask_area_frac") is None or row.get("mask_aspect") is None or not os.path.isfile(path):
                out[config][row["id"]] = {"status": "NOT_APPLICABLE", "reason": "no_chicken_crop_or_features"}
                continue
            if config == "depth_assisted_vision" and row.get("depth_separation") is None:
                out[config][row["id"]] = {"status": "NOT_APPLICABLE", "reason": "no_depth_features"}
                continue
            prompt = build_prompt(config, row)
            assert_prompt_leak_free(prompt, row["actual_kg"])
            t0 = time.time()
            try:
                result = estimator(config, prompt, open(path, "rb").read())
            except Exception as exc:  # noqa: BLE001
                result = {"status": "UNAVAILABLE", "reason": type(exc).__name__}
            result["latency_s"] = round(time.time() - t0, 2)
            out[config][row["id"]] = result
    return out


def summarise_live(rows, outcomes):
    actual = {r["id"]: r["actual_kg"] for r in rows}
    results = []
    for config, per in outcomes.items():
        ok = {i: o["kg"] for i, o in per.items() if o["status"] == "OK"}
        counts = {s: sum(1 for o in per.values() if o["status"] == s) for s in ("OK", "UNAVAILABLE", "FAILED", "NOT_APPLICABLE")}
        entry = {"candidate": config, "kind": "live", "n_eligible": len(per), "counts": counts,
                 "coverage": counts["OK"] / len(per) if per else 0.0,
                 "predictions": ok, "latency_s_mean": _mean([o.get("latency_s") for o in per.values() if o.get("latency_s") is not None]),
                 "reasons": sorted({o.get("reason") for o in per.values() if o.get("reason")})}
        entry["metrics"] = _metrics([actual[i] for i in ok], list(ok.values())) if ok else None
        results.append(entry)
    return results


def _mean(xs):
    return round(sum(xs) / len(xs), 3) if xs else None


def _metrics(actual, predicted):
    m = eval_metrics.regression_metrics(actual, predicted)
    apes = [eval_metrics.absolute_percentage_error(p, a) for a, p in zip(actual, predicted)]
    return {"n": m["n"], "mae": m["mae"], "mape_pct": m["mape_pct"], "rmse": m["rmse"],
            "accuracy_score_pct": eval_metrics.scanner_accuracy_score(m["mape_pct"]), "max_ape_pct": max(apes),
            "max_abs_error_kg": max(abs(p - a) for a, p in zip(actual, predicted))}


def run_offline(rows):
    results = []
    for name, (features, model) in OFFLINE.items():
        t0 = time.time()
        groups = [r.get("group_id") or r["id"] for r in rows]       # photos of one animal are never split across folds
        out = rr.loo_evaluate(rows, features, model, groups=groups)
        preds = out.get("predictions") or {}
        needed = [r for r in rows if all(r.get(f) is not None for f in features)]
        entry = {"candidate": name, "kind": "offline", "model": model, "features": features, "n_eligible": len(rows),
                 "n_predicted": len(preds), "coverage": len(preds) / len(rows) if rows else 0.0,
                 "feature_availability": {f: sum(1 for r in rows if r.get(f) is not None) for f in features},
                 "latency_s_total": round(time.time() - t0, 3), "predictions": preds,
                 "metrics": ({**_metrics([r["actual_kg"] for r in rows if r["id"] in preds], [preds[r["id"]] for r in rows if r["id"] in preds])}
                             if preds else None),
                 "status": "OK" if preds else ("NOT_APPLICABLE" if not needed else "FAILED")}
        results.append(entry)
    return results


def recorded_ai_baseline(rows):
    """The AI weight estimate stored at scan time, scored against the physical label. Coverage counts rows that have one.
    This is a historical comparison (what the scanner showed), not a new live request."""
    have = [r for r in rows if r.get("ai_estimate_kg")]
    preds = {r["id"]: r["ai_estimate_kg"] for r in have}
    return {"candidate": "recorded_ai_estimate", "kind": "recorded", "n_eligible": len(rows), "n_predicted": len(have),
            "coverage": len(have) / len(rows) if rows else 0.0, "predictions": preds,
            "metrics": _metrics([r["actual_kg"] for r in have], [r["ai_estimate_kg"] for r in have]) if len(have) >= 2 else None,
            "status": "OK" if len(have) >= 2 else "NOT_APPLICABLE", "latency_s_total": 0.0}


def dual_vision_report(out_dir, rows):
    """Dual-vision VERIFIER, scored from reads already cached by extract_weight_labels (no new requests).
    It verifies scale DIGITS; it does not predict weight, so it has no weight-error metrics."""
    path = os.path.join(out_dir, "results", "scale_reads.json")
    if not os.path.isfile(path):
        return {"candidate": "dual_vision_verifier", "kind": "verifier", "status": "PENDING",
                "note": "no cached secondary reads; run extract_weight_labels.py first"}
    from scripts.extract_weight_labels import digits_match
    from services import research_dataset as rd
    labels = rd.load_labels(os.path.join(out_dir, "labels.csv"))
    manifest = {e["sample_id"]: e for e in json.load(open(os.path.join(out_dir, "manifest.json")))["samples"]}
    cache = json.load(open(path))
    crops = os.path.join(out_dir, "processed", "scale_crops")
    import hashlib
    counts = {"digits_match": 0, "digits_differ": 0, "no_read": 0}
    for row in rows:
        crop = os.path.join(crops, f"{row['id']}.jpg")
        key = hashlib.sha256(open(crop, "rb").read()).hexdigest()[:16] if os.path.isfile(crop) else None
        read2 = ((cache.get(key) or {}).get("read2") or {}) if key else {}
        if not read2.get("value"):
            counts["no_read"] += 1
        elif digits_match(read2["value"], row["actual_kg"]):
            counts["digits_match"] += 1
        else:
            counts["digits_differ"] += 1
    n = sum(counts.values())
    return {"candidate": "dual_vision_verifier", "kind": "verifier", "status": "OK" if n else "PENDING", "n_eligible": n,
            "counts": counts, "note": "digit agreement with the verified label (decimal point ignored); the verifier "
            "does not predict weight. The labels it is scored on were themselves corroborated using these reads, so "
            "this is NOT an independent accuracy measure."}


def render_markdown(summary):
    lines = [f"# Weight benchmark ({summary['label_policy']})", "",
             f"Eligible chickens: {summary['eligible_n']} | validation: leave-one-chicken-out | "
             "live comparisons: " + summary["live_status"], "",
             "| config | kind | n | coverage | MAPE % | accuracy score % | MAE kg | RMSE kg | max err kg | latency s | status |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in summary["results"]:
        if r["kind"] == "verifier":
            lines.append(f"| {r['candidate']} | verifier | {r.get('n_eligible', '-')} | - | - | - | - | - | - | - | {r['status']} |")
            continue
        m = r.get("metrics")
        lat = r.get("latency_s_mean") if r["kind"] == "live" else r.get("latency_s_total")
        status = r.get("status") or ("PENDING" if r.get("pending") else ("OK" if m else "UNAVAILABLE/NO-RESULT"))
        cells = (f"{m['mape_pct']:.1f} | {m['accuracy_score_pct']:.1f} | {m['mae']:.3f} | {m['rmse']:.3f} | {m['max_abs_error_kg']:.3f}"
                 if m else "n/a | n/a | n/a | n/a | n/a")
        n = m["n"] if m else 0
        lines.append(f"| {r['candidate']} | {r['kind']} | {n} | {r['coverage'] * 100:.0f}% | {cells} | {lat if lat is not None else '-'} | {status} |")
    lines += ["", "Pending / unavailable live configurations are NOT results. A small n means the figures are anecdotes, not evidence.", ""]
    return "\n".join(lines)


def main(argv=None, estimator=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--live", action="store_true", help="also call AI providers (needs working keys)")
    ap.add_argument("--include-pending", action="store_true")
    ap.add_argument("--accepted-csv", default=None, help="extra ACCEPTED research samples (research_training_samples.csv)")
    args = ap.parse_args(argv)
    from scripts.evaluate_weight_regression import load_rows
    try:
        rows, excluded, total = load_rows(args.out, args.include_pending)
    except FileNotFoundError as exc:
        print(f"ERROR: dataset file missing ({exc.filename}); run prepare/extract scripts first")
        return 2
    invalid = 0
    if args.accepted_csv and os.path.isfile(args.accepted_csv):
        with open(args.accepted_csv, newline="", encoding="utf-8") as fh:
            for rec in csv.DictReader(fh):
                try:
                    row = {k: (v if k in TEXT_COLUMNS else float(v)) for k, v in rec.items() if v not in (None, "")}
                    if not row.get("id") or not row.get("actual_kg", 0) > 0 or row.get("label_source") not in ("scale", "user"):
                        raise ValueError("not a valid labelled record")
                    rows.append(row)
                except (TypeError, ValueError):
                    invalid += 1                                    # counted, never silently used
    for r in rows:
        rr.assert_no_leakage([k for k in r if k not in NON_FEATURE_COLUMNS])
    results = run_offline(rows) if len(rows) >= 3 else []
    results.append(recorded_ai_baseline(rows))
    live_status = "PENDING (not requested; use --live)"
    if args.live and rows:
        outcomes = run_live(rows, os.path.join(args.out, "processed", "chicken_crops"), estimator or default_live_estimator())
        results += summarise_live(rows, outcomes)
        live_status = "ran (UNAVAILABLE/FAILED/NOT_APPLICABLE counted separately)"
    else:
        results += [{"candidate": c, "kind": "live", "n_eligible": len(rows), "coverage": 0.0, "metrics": None, "pending": True,
                     "status": "PENDING"} for c in LIVE]
    results.append(dual_vision_report(args.out, rows) if os.path.isdir(args.out) else {"candidate": "dual_vision_verifier", "kind": "verifier", "status": "PENDING"})
    summary = {"eligible_n": len(rows), "excluded": excluded, "label_policy": "VERIFIED + PENDING_REVIEW" if args.include_pending else "VERIFIED only",
               "live_status": live_status, "invalid_research_records": invalid, "results": results,
               "caveat": "pilot data; results cannot approve any model"}
    os.makedirs(os.path.join(args.out, "results"), exist_ok=True)
    json.dump(summary, open(os.path.join(args.out, "results", "benchmark.json"), "w", encoding="utf-8"), indent=1, default=str)
    md = render_markdown(summary)
    open(os.path.join(args.out, "results", "benchmark.md"), "w", encoding="utf-8").write(md)
    # per-chicken comparison
    names = [r["candidate"] for r in results if r.get("predictions") is not None]
    with open(os.path.join(args.out, "results", "benchmark_per_chicken.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["sample_id", "actual_kg"] + names)
        for row in rows:
            wr.writerow([row["id"], row["actual_kg"]] + [(next(r for r in results if r["candidate"] == n)["predictions"].get(row["id"], "")) for n in names])
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
