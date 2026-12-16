"""Deeper analysis of the three-model GEL benchmark, computed ONLY from the dumps written by evaluate_gel_v2.py (no new inference, no thresholds changed).

  python scripts/analyze_gel_v2.py            -> docs/gel_v2/evaluation/analysis.json  and  analysis_tables.md

Contents
  1. per-group-size table (0,1..6,>6) for every model at its frozen thresholds and at production defaults (0.5/0.5), TEST and DEV
  2. overall counting / detection metrics incl. RMSE, zero-detection failures, over-limit accuracy, latency P50/P95, peak RSS, size
  3. camera-day CLUSTER bootstrap (images from one camera-day are correlated) for V2-V1 and V2-original differences
  4. group-disjoint sensitivity: test images that share a camera-day or a near-duplicate (dHash-256 Hamming <= 6) with ANY dev image are removed
  5. NMS / overlap sweep on DEV only (nothing here selects a threshold; thresholds were frozen earlier from dev by `freeze`)
  6. complementarity: ground-truth birds the original detector matches that GEL V2 misses (and vice versa)
Thresholds and the pre-registered rule are never modified by this script.
"""
from __future__ import annotations

import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import evaluate_gel_models as egm  # noqa: E402
import pio_metrics as pm  # noqa: E402

BACKEND = egm.BACKEND
OUT = os.path.join(BACKEND, "docs", "gel_v2", "evaluation")
LABELS = ["original", "pio_v1", "gel_v2"]
BUCKETS = ["0", "1", "2", "3", "4", "5", "6", ">6"]


def load():
    frozen = json.load(open(os.path.join(OUT, "frozen_config.json"), encoding="utf-8"))
    dumps = {(l, r): json.load(open(os.path.join(OUT, "dumps", f"{l}_{r}.json"), encoding="utf-8")) for l in LABELS for r in ("dev", "test")}
    return frozen, dumps


def bucket(n):
    return "0" if n == 0 else str(n) if n <= 6 else ">6"


def per_image(rec, conf):
    gt = np.array(rec["gt"], float).reshape(-1, 4)
    pred = np.array(rec["pred"], float).reshape(-1, 4)
    sc = np.array(rec["conf"], float)
    keep = sc >= conf
    tp, used, dup = pm.match(pred[keep], sc[keep], gt, 0.5)
    n_tp = int(tp.sum())
    return {"file": rec["file"], "camera_day": rec["camera_day"], "gt": len(gt), "pred": int(keep.sum()), "tp": n_tp, "fp": int((~tp & ~dup).sum()), "dup": int(dup.sum()),
            "missed": len(gt) - n_tp, "bucket": bucket(len(gt)), "matched_gt": [int(i) for i in np.where(used)[0]]}


def rows_for(dumps, label, role, conf, nms, mode="production"):
    return [per_image(r, conf) for r in dumps[(label, role)]["runs"][f"{mode}/{nms}"]]


def agg(rows):
    tp = sum(r["tp"] for r in rows); fp = sum(r["fp"] for r in rows); ms = sum(r["missed"] for r in rows)
    p = tp / max(tp + fp, 1); rc = tp / max(tp + ms, 1)
    f1 = 2 * p * rc / max(p + rc, 1e-9)
    r16 = [r for r in rows if 1 <= r["gt"] <= 6]
    err = np.array([r["pred"] - r["gt"] for r in rows], float) if rows else np.zeros(1)
    gtp = [r for r in rows if r["gt"] > 0]
    over = [r for r in rows if r["gt"] > 6]
    return {"images": len(rows), "precision": p, "recall": rc, "f1": f1, "tp": tp, "fp": fp, "missed": ms, "duplicates": sum(r["dup"] for r in rows),
            "exact_all": float(np.mean([r["pred"] == r["gt"] for r in rows])) if rows else None,
            "exact_1to6": float(np.mean([r["pred"] == r["gt"] for r in r16])) if r16 else None, "n_1to6": len(r16),
            "mae": float(np.abs(err).mean()), "rmse": float(np.sqrt((err ** 2).mean())), "bias": float(err.mean()),
            "zero_detection_failures": f"{sum(1 for r in gtp if r['pred'] == 0)}/{len(gtp)}",
            "over_limit_recognised(>6 gt -> pred>6)": float(np.mean([r["pred"] > 6 for r in over])) if over else None, "n_over": len(over),
            "false_over_alarm_1to6(pred>6)": float(np.mean([r["pred"] > 6 for r in r16])) if r16 else None,
            "empty_images_with_detection": f"{sum(1 for r in rows if r['gt'] == 0 and r['pred'] > 0)}/{sum(1 for r in rows if r['gt'] == 0)}"}


def by_group(rows):
    out = {}
    for b in BUCKETS:
        rs = [r for r in rows if r["bucket"] == b]
        if not rs:
            continue
        tp = sum(r["tp"] for r in rs); fp = sum(r["fp"] for r in rs); ms = sum(r["missed"] for r in rs)
        out[b] = {"images": len(rs), "mean_actual": float(np.mean([r["gt"] for r in rs])), "mean_predicted": float(np.mean([r["pred"] for r in rs])),
                  "exact": float(np.mean([r["pred"] == r["gt"] for r in rs])), "undercount_freq": float(np.mean([r["pred"] < r["gt"] for r in rs])),
                  "overcount_freq": float(np.mean([r["pred"] > r["gt"] for r in rs])), "avg_missed": ms / len(rs), "avg_false_positives": fp / len(rs),
                  "recall": tp / max(tp + ms, 1) if (tp + ms) else None, "precision": tp / max(tp + fp, 1) if (tp + fp) else None}
    return out


def settings(frozen, label):
    s = frozen["models"][label]["selected"]
    return {"frozen": (s["conf"], s["nms_iou"]), "default": (0.5, 0.5)}


def cluster_bootstrap(rows_by_label, n=2000, seed=5):
    """Resample CAMERA-DAYS (not images). Returns 95% percentile intervals for V2-V1 and V2-original differences."""
    days = sorted({r["camera_day"] for r in rows_by_label["gel_v2"]})
    idx = {l: {} for l in LABELS}
    for l in LABELS:
        for r in rows_by_label[l]:
            idx[l].setdefault(r["camera_day"], []).append(r)
    rng = random.Random(seed)
    res = {k: [] for k in ("f1_v2_minus_v1", "recall_v2_minus_v1", "exact1to6_v2_minus_v1", "f1_v2_minus_orig", "recall_v2_minus_orig", "exact1to6_v2_minus_orig")}
    for _ in range(n):
        pick = [rng.choice(days) for _ in days]
        a = {l: agg([r for d in pick for r in idx[l].get(d, [])]) for l in LABELS}
        for ref, tag in (("pio_v1", "v1"), ("original", "orig")):
            res[f"f1_v2_minus_{tag}"].append(a["gel_v2"]["f1"] - a[ref]["f1"])
            res[f"recall_v2_minus_{tag}"].append(a["gel_v2"]["recall"] - a[ref]["recall"])
            e2, er = a["gel_v2"]["exact_1to6"], a[ref]["exact_1to6"]
            if e2 is not None and er is not None:
                res[f"exact1to6_v2_minus_{tag}"].append(e2 - er)
    return {"camera_days": len(days), "resamples": n, **{k: {"p2.5": float(np.percentile(v, 2.5)), "median": float(np.median(v)), "p97.5": float(np.percentile(v, 97.5))} for k, v in res.items() if v}}


def disjoint_test_files(dumps):
    """Strict check, reusing the dataset preparer's grouping over ALL 2,598 GEL images (camera-day + all-pairs dHash-256 Hamming<=6 + identical bytes, transitive).
    A test image is removed if its component also contains any dev image (the link may run through a non-benchmark image, which a pairwise check cannot see)."""
    import prepare_gel_v2_dataset as prep
    gel = prep.index_gel()
    prep.group_gel(gel)
    comp = {r["rel"]: r["component"] for r in gel}
    dev = {x["file"] for x in dumps[("gel_v2", "dev")]["runs"]["production/0.5"]}
    test = [x["file"] for x in dumps[("gel_v2", "test")]["runs"]["production/0.5"]]
    dev_comp = {}
    for f in dev:
        dev_comp.setdefault(comp[f], []).append(f)
    return {f: f"component shared with dev image(s): {[os.path.basename(g)[:44] for g in dev_comp[comp[f]]]}" for f in test if comp[f] in dev_comp}


def sweep_dev(dumps):
    """DEV only. Read-only information about NMS behaviour for overlapping birds; the frozen thresholds were chosen earlier."""
    out = {}
    for l in LABELS:
        out[l] = {}
        for nms in (0.45, 0.5, 0.6, 0.7):
            for conf in (0.25, 0.35, 0.5, 0.6):
                rows = rows_for(dumps, l, "dev", conf, nms)
                a = agg(rows)
                g56 = agg([r for r in rows if r["gt"] in (5, 6)])
                out[l][f"conf{conf}_nms{nms}"] = {"precision": a["precision"], "recall": a["recall"], "f1": a["f1"], "duplicates": a["duplicates"], "fp": a["fp"], "exact_1to6": a["exact_1to6"],
                                                 "exact_5or6": g56["exact_1to6"], "n_5or6": g56["images"]}
    return out


def complementarity(frozen, dumps):
    c = {}
    for role in ("test", "dev"):
        cfgs = {l: settings(frozen, l)["frozen"] for l in LABELS}
        rows = {l: rows_for(dumps, l, role, *cfgs[l]) for l in LABELS}
        tot = only_orig = only_v2 = both = only_v1 = 0
        for i in range(len(rows["gel_v2"])):
            o, v1, v2 = set(rows["original"][i]["matched_gt"]), set(rows["pio_v1"][i]["matched_gt"]), set(rows["gel_v2"][i]["matched_gt"])
            tot += rows["gel_v2"][i]["gt"]
            only_orig += len(o - v2); only_v2 += len(v2 - o); both += len(o & v2); only_v1 += len(v1 - v2)
        c[role] = {"gt_birds": tot, "matched_by_both_original_and_v2": both, "matched_only_by_original_not_v2": only_orig, "matched_only_by_v2_not_original": only_v2,
                   "matched_by_pio_v1_but_not_v2": only_v1,
                   "note": "frozen thresholds, production filters; overhead GEL only, so this says nothing about side-view / smartphone complementarity"}
    return c


def md_table(title, groups):
    lines = [f"### {title}", "", "| group | n | actual | pred | exact | under | over | missed/img | FP/img | recall | precision |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for b, v in groups.items():
        f = lambda x: "n/a" if x is None else f"{x:.3f}"  # noqa: E731
        lines.append(f"| {b} | {v['images']} | {v['mean_actual']:.1f} | {v['mean_predicted']:.1f} | {f(v['exact'])} | {f(v['undercount_freq'])} | {f(v['overcount_freq'])} | {v['avg_missed']:.2f} | {v['avg_false_positives']:.2f} | {f(v['recall'])} | {f(v['precision'])} |")
    return lines + [""]


def main():
    frozen, dumps = load()
    result = {"notes": "computed from dumps only; frozen thresholds from DEV; see evaluate_gel_v2.py", "frozen": {l: settings(frozen, l) for l in LABELS}, "overall": {}, "by_group": {}, "latency": {}}
    md = ["# GEL V2 supplementary analysis (generated by scripts/analyze_gel_v2.py)", ""]
    rows_cache = {}
    for role in ("test", "dev"):
        for cfgname in ("frozen", "default"):
            for l in LABELS:
                conf, nms = settings(frozen, l)[cfgname]
                rows = rows_for(dumps, l, role, conf, nms)
                rows_cache[(role, cfgname, l)] = rows
                result["overall"].setdefault(role, {}).setdefault(cfgname, {})[l] = agg(rows)
                result["by_group"].setdefault(role, {}).setdefault(cfgname, {})[l] = by_group(rows)
    for l in LABELS:
        d = dumps[(l, "test")]
        result["latency"][l] = {"median_ms": d["latency_ms"]["production/0.5"]["median"], "p95_ms": d["latency_ms"]["production/0.5"]["p95"], "peak_rss_mb": d["peak_rss_mb"], "size_mb": d["model"]["size_mb"],
                                "sha256": d["model"]["sha256"], "load_state": d["model"]["active"]}
    # bootstrap, per role at frozen thresholds
    for role in ("test", "dev"):
        result.setdefault("bootstrap_camera_day_frozen", {})[role] = cluster_bootstrap({l: rows_cache[(role, "frozen", l)] for l in LABELS})
    # group-disjoint sensitivity
    bad = disjoint_test_files(dumps)
    result["group_disjoint_test"] = {"excluded_test_images": bad, "n_excluded": len(bad), "n_remaining": 150 - len(bad), "overall_frozen": {}}
    for l in LABELS:
        keep = [r for r in rows_cache[("test", "frozen", l)] if r["file"] not in bad]
        result["group_disjoint_test"]["overall_frozen"][l] = agg(keep)
    result["dev_nms_sweep"] = sweep_dev(dumps)
    result["complementarity"] = complementarity(frozen, dumps)
    json.dump(result, open(os.path.join(OUT, "analysis.json"), "w"), indent=1, default=float)

    f = lambda x: "n/a" if x is None else (f"{x:.3f}" if isinstance(x, float) else str(x))  # noqa: E731
    for role in ("test", "dev"):
        for cfgname in ("frozen", "default"):
            md += [f"## {role.upper()} — {cfgname} thresholds " + str({l: settings(frozen, l)[cfgname] for l in LABELS}), "",
                   "| metric | original | PIO V1 | GEL V2 |", "|---|---|---|---|"]
            keys = ["images", "precision", "recall", "f1", "exact_all", "exact_1to6", "n_1to6", "mae", "rmse", "bias", "fp", "missed", "duplicates", "zero_detection_failures",
                    "over_limit_recognised(>6 gt -> pred>6)", "false_over_alarm_1to6(pred>6)", "empty_images_with_detection"]
            for k in keys:
                md.append(f"| {k} | " + " | ".join(f(result["overall"][role][cfgname][l][k]) for l in LABELS) + " |")
            md.append("")
    for role, cfgname in (("test", "frozen"), ("test", "default")):
        for l in LABELS:
            md += md_table(f"{role.upper()} by group size — {l} — {cfgname}", result["by_group"][role][cfgname][l])
    md += ["## Camera-day cluster bootstrap (95% percentile interval of the DIFFERENCE, frozen thresholds)", "", "```", json.dumps(result["bootstrap_camera_day_frozen"], indent=1), "```", ""]
    md += ["## Group-disjoint sensitivity (test images sharing a camera-day or near-duplicate with any dev image removed)", "", f"excluded: {len(bad)}", ""]
    for fl, why in bad.items():
        md.append(f"- `{os.path.basename(fl)[:60]}` — {why}")
    md += ["", "| metric | original | PIO V1 | GEL V2 |", "|---|---|---|---|"]
    for k in ("images", "precision", "recall", "f1", "exact_1to6", "n_1to6", "mae", "rmse"):
        md.append(f"| {k} | " + " | ".join(f(result["group_disjoint_test"]["overall_frozen"][l][k]) for l in LABELS) + " |")
    md += ["", "## Complementarity (GT birds matched by whom)", "", "```", json.dumps(result["complementarity"], indent=1), "```", ""]
    md += ["## Latency / memory / size (GEL test run, production/0.5)", "", "| model | median ms | p95 ms | peak RSS MB | size MB |", "|---|---|---|---|---|"]
    for l in LABELS:
        x = result["latency"][l]
        md.append(f"| {l} | {x['median_ms']:.0f} | {x['p95_ms']:.0f} | {x['peak_rss_mb']:.0f} | {x['size_mb']} |")
    open(os.path.join(OUT, "analysis_tables.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("wrote analysis.json, analysis_tables.md; excluded", len(bad))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
