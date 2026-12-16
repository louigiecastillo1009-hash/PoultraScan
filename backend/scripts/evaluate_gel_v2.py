"""Three-model comparison (original YOLO / PIO V1 / GEL-assisted V2) on the SAME held-out images, with the pre-registered rule applied.

Reuses scripts/evaluate_gel_models.py (the application's own detector code path, one detector per process, loud failure when a candidate
silently falls back to the original). All output goes to docs/gel_v2/evaluation/; the two-model benchmark in docs/gel/model_comparison/ is only READ
(its manifest and its original/pio_v1 dumps are copied, checksummed, never modified).

  python scripts/evaluate_gel_v2.py setup
  python scripts/evaluate_gel_v2.py run --role dev  --candidate-path models/candidates/poultryscan_gel_yolo_v2.onnx --label gel_v2
  python scripts/evaluate_gel_v2.py freeze                 # thresholds from DEV only (pre-registered rule); writes frozen_config.json
  python scripts/evaluate_gel_v2.py run --role test --candidate-path models/candidates/poultryscan_gel_yolo_v2.onnx --label gel_v2   # refuses without freeze
  python scripts/evaluate_gel_v2.py pio-test               # PIO held-out test at the fixed setting (refuses without freeze); needs ultralytics
  python scripts/evaluate_gel_v2.py report                 # metrics, visuals, verdict.json, GEL_V2_EVALUATION.md

Interpretation recorded BEFORE any result existed: a guard of selection_rule.yaml counts as held only if it holds BOTH at the model's own frozen
thresholds AND at production defaults (conf 0.5 / NMS 0.5). Rates are fractions. Nothing here changes a threshold or activates a model.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import yaml  # noqa: E402

import evaluate_gel_models as egm  # noqa: E402
import pio_metrics as pm  # noqa: E402

BACKEND = egm.BACKEND
SRC_DIR = egm.OUT                                                        # docs/gel/model_comparison (read-only source of the manifest + baseline dumps)
OUT = os.path.join(BACKEND, "docs", "gel_v2", "evaluation")
RULE = os.path.join(BACKEND, "training", "gel_v2", "selection_rule.yaml")
PREP = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental")
LABELS = ["original", "pio_v1", "gel_v2"]
CANDIDATES = {"pio_v1": "models/candidates/poultryscan_pio_yolo_v1.onnx", "gel_v2": "models/candidates/poultryscan_gel_yolo_v2.onnx", "original": "models/chicken_counter.onnx"}
egm.OUT = OUT                                                           # every egm stage now reads/writes the isolated folder


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def rule():
    return yaml.safe_load(open(RULE, encoding="utf-8"))


def setup(_):
    os.makedirs(os.path.join(OUT, "dumps"), exist_ok=True)
    info = json.load(open(os.path.join(SRC_DIR, "eval_manifest_info.json"), encoding="utf-8"))
    mf = os.path.join(SRC_DIR, "eval_manifest.csv")
    if sha(mf) != info["manifest_sha256"]:
        raise SystemExit("benchmark manifest changed since it was built")
    for n in ("eval_manifest.csv", "eval_manifest_info.json"):
        shutil.copyfile(os.path.join(SRC_DIR, n), os.path.join(OUT, n))
    copied = {}
    for label in ("original", "pio_v1"):
        for role in ("dev", "test"):
            src = os.path.join(SRC_DIR, "dumps", f"{label}_{role}.json")
            dst = os.path.join(OUT, "dumps", f"{label}_{role}.json")
            shutil.copyfile(src, dst)
            copied[f"{label}_{role}"] = sha(dst)
    json.dump({"copied_from": os.path.relpath(SRC_DIR, BACKEND), "dump_sha256": copied, "manifest_sha256": info["manifest_sha256"], "rule_sha256": sha(RULE)},
              open(os.path.join(OUT, "setup.json"), "w"), indent=1)
    print("setup done; rule sha256", sha(RULE)[:16])
    return 0


def run(a):
    ns = argparse.Namespace(role=a.role, detector="candidate", candidate_path=a.candidate_path, label=a.label, limit=a.limit)
    return egm.stage_run(ns)


def freeze(_):
    r = rule()["postprocessing_freeze"]
    min_p = 0.85
    out = {"frozen_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"), "rule_file_sha256": sha(RULE), "rule": r["rule"], "grid": r["grid"], "models": {}}
    for label in LABELS:
        d = json.load(open(os.path.join(OUT, "dumps", f"{label}_dev.json"), encoding="utf-8"))
        table = []
        for nms in egm.TUNE_NMS:
            for c in egm.TUNE_CONF:
                s = egm.score(d["runs"][f"production/{nms}"], c)
                table.append({"conf": c, "nms_iou": nms, "f1": s["detection"]["f1"] or 0.0, "precision": s["detection"]["precision"] or 0.0, "recall": s["detection"]["recall"] or 0.0,
                              "mae": s["counting"]["mae"], "exact": s["counting"]["exact_count_accuracy"]})
        ok = [t for t in table if t["precision"] >= min_p]
        pool, unmet = (ok, False) if ok else (table, True)
        best = max(pool, key=lambda t: (t["f1"], -t["mae"]))
        out["models"][label] = {"sha256": d["model"]["sha256"], "selected": best, "precision_constraint_unmet": unmet, "dev_grid": table}
        print(label, "selected", {k: round(v, 3) for k, v in best.items()}, "(constraint unmet: fell back to F1 only)" if unmet else "")
    json.dump(out, open(os.path.join(OUT, "frozen_config.json"), "w"), indent=2)
    return 0


def pio_test(_):
    """PIO held-out test at the fixed (not tuned) setting. Requires a frozen config so the order dev -> freeze -> test is enforced."""
    if not os.path.exists(os.path.join(OUT, "frozen_config.json")):
        print("Refusing: run `freeze` first.", file=sys.stderr)
        return 4
    sys.path.insert(0, os.path.join(BACKEND, "training", "gel_v2"))
    import count_eval
    from ultralytics import YOLO
    res = {}
    for label in LABELS:
        p = os.path.join(BACKEND, CANDIDATES[label])
        if not os.path.exists(p):
            print("missing", p, file=sys.stderr)
            return 3
        res[label] = count_eval.count_eval(YOLO(p, task="detect"), PREP, "test_pio.txt")
        res[label]["sha256"] = sha(p)
        print(label, {k: round(v, 3) for k, v in res[label].items() if isinstance(v, float)})
    json.dump({"list": "test_pio.txt", "setting": {"conf": 0.35, "iou": 0.5, "match_iou": 0.5}, "models": res}, open(os.path.join(OUT, "pio_test.json"), "w"), indent=1)
    return 0


# ----------------------------------------------------------------------------------------------- verdict
def empty_hits(recs, conf):
    return sum(1 for r in recs if len(r["gt"]) == 0 and sum(c >= conf for c in r["conf"]) > 0), sum(1 for r in recs if len(r["gt"]) == 0)


def metrics_for(label, frozen, dumps):
    sel = frozen["models"][label]["selected"]
    out = {}
    for name, cfg in (("frozen", {"conf": sel["conf"], "nms_iou": sel["nms_iou"]}), ("default", dict(egm.PRODUCTION))):
        recs = dumps[(label, "test")]["runs"][f"production/{cfg['nms_iou']}"]
        s = egm.score(recs, cfg["conf"])
        n16 = egm.score([r for r in recs if r["bucket"] in "123456" and r["bucket"] != "0" and len(r["bucket"]) == 1], cfg["conf"])
        hits, n0 = empty_hits(recs, cfg["conf"])
        out[name] = {"cfg": cfg, "precision": s["detection"]["precision"], "recall": s["detection"]["recall"], "f1": s["detection"]["f1"], "mAP50": s["detection"]["mAP50"],
                     "mAP50_95": s["detection"]["mAP50_95"], "dups": s["detection"]["duplicate_detections"], "exact_1to6": n16["counting"].get("exact_count_accuracy"),
                     "false_over": s["over_limit"]["false_over_limit_alarms"], "over_detected": s["over_limit"]["over_limit_detected"], "empty_hits": hits, "empty_n": n0,
                     "mae": s["counting"]["mae"], "bias": s["counting"]["bias"], "exact_all": s["counting"]["exact_count_accuracy"], "fp": s["detection"]["false_positives"],
                     "missed": s["detection"]["missed_chickens"]}
    return out


def val_acceptance(r, meta_path=None, counts=None):
    """selection_rule.yaml -> full_training_acceptance_on_val_selection, applied to the numbers the notebook recorded for the SELECTED checkpoint.

    Added after the first report run: decide() originally skipped this REJECTED clause. The rule text was not changed; the code was brought in line
    with it (the correction can only make the verdict stricter).
    """
    meta_path = meta_path or os.path.join(BACKEND, "models", "candidates", "poultryscan_gel_yolo_v2_metadata.json")
    if counts is None:
        if not os.path.exists(meta_path):
            return None
        counts = json.load(open(meta_path, encoding="utf-8"))["validation"]["val_selection_counting_fixed_setting"]
    v = counts
    a = r["full_training_acceptance_on_val_selection"]
    hits, n0 = (int(x) for x in v["negative_images_with_any_detection"].split("/"))
    max_hits = int(a["empty_images_with_detection_max"].split("/")[0])
    checks = {"recall": (v["recall"], a["recall_min"], v["recall"] >= a["recall_min"]),
              "precision": (v["precision"], a["precision_min"], v["precision"] >= a["precision_min"]),
              "f1": (v["f1"], a["f1_min"], v["f1"] >= a["f1_min"]),
              "exact_count_1to6": (v["exact_count_1to6"], a["exact_count_1to6_min"], v["exact_count_1to6"] >= a["exact_count_1to6_min"]),
              "empty_images_with_detection": (hits, max_hits, hits <= max_hits)}
    return {"ok": all(c[2] for c in checks.values()), "checks": {k: {"value": c[0], "threshold": c[1], "pass": bool(c[2])} for k, c in checks.items()}, "source": os.path.relpath(meta_path, BACKEND)}


def decide(m, dumps, pio, r, smartphone_evidence=False, hard_negative_evidence=False, val_counts=None):
    g = r["guards_on_gel_heldout_test"]
    v1, v2 = m["pio_v1"], m["gel_v2"]
    guards = {}
    for cfg in ("frozen", "default"):
        a, b = v2[cfg], v1[cfg]
        guards[cfg] = {
            "f1_delta": a["f1"] - b["f1"] >= g["f1_min_delta_vs_pio_v1"],
            "recall_delta": a["recall"] - b["recall"] >= g["recall_min_delta_vs_pio_v1"],
            "precision_drop": b["precision"] - a["precision"] <= g["precision_max_drop_vs_pio_v1"],
            "exact_1to6_delta": (a["exact_1to6"] or 0) - (b["exact_1to6"] or 0) >= g["exact_count_1to6_min_delta_vs_pio_v1"],
            "false_over_alarm": (a["false_over"] or 0) - (b["false_over"] or 0) <= g["false_over_limit_alarm_on_1to6_max_pct_points_above_pio_v1"] / 100.0,
            "over_limit_detection": (a["over_detected"] or 0) >= g["over_limit_detection_min"],
            "empty_images": a["empty_hits"] <= b["empty_hits"],
            "duplicates": a["dups"] <= b["dups"]}
    held = {k: guards["frozen"][k] and guards["default"][k] for k in guards["frozen"]}
    res_ok, res = True, {}
    rs = r["resources"]
    lat = lambda l: dumps[(l, "test")]["latency_ms"]["production/0.5"]["median"]  # noqa: E731
    res["median_latency_ratio_vs_original"] = lat("gel_v2") / lat("original")
    res["peak_rss_mb_above_original"] = dumps[("gel_v2", "test")]["peak_rss_mb"] - dumps[("original", "test")]["peak_rss_mb"]
    res["onnx_size_mb"] = dumps[("gel_v2", "test")]["model"]["size_mb"]
    res_ok = (res["median_latency_ratio_vs_original"] <= rs["median_cpu_latency_max_ratio_vs_original"] and res["peak_rss_mb_above_original"] <= rs["peak_rss_max_mb_above_original"]
              and res["onnx_size_mb"] <= rs["onnx_file_size_max_mb"])
    pio_ok = None
    if pio:
        pg = r["guards_on_pio_test"]
        a, b = pio["models"]["gel_v2"], pio["models"]["pio_v1"]
        pio_ok = (b["f1"] - a["f1"] <= pg["f1_max_drop_vs_pio_v1"]) and (b["exact_count_1to6"] - a["exact_count_1to6"] <= pg["exact_count_1to6_max_drop_vs_pio_v1"])
    parity_path = os.path.join(OUT, "parity_raw.json")              # written by scripts/verify_onnx_parity.py --out
    parity = json.load(open(parity_path)) if os.path.exists(parity_path) else None
    parity_ok = None
    if parity is not None:
        mr = parity["match_rate"]
        contract_ok = list(parity["contract"]["output"][1]) == [1, 5, 8400]
        parity_ok = bool(min(mr["of_pytorch_boxes"], mr["of_onnx_boxes"]) >= rs["pytorch_onnx_parity_boxes_matched_fraction_min"] and contract_ok)
    n_held = sum(held.values())
    va = val_acceptance(r, counts=val_counts)
    rejected = (not res_ok) or parity_ok is False or n_held < 6 or pio_ok is False or (va is not None and not va["ok"])
    missing = [k for k, v in (("pio_test", pio_ok), ("parity", parity_ok), ("val_acceptance", None if va is None else va["ok"])) if v is None]
    reasons = [name for name, bad in (("resource guard", not res_ok), ("parity", parity_ok is False), ("fewer than 6/8 GEL-test guards", n_held < 6),
                                      ("PIO-test guard", pio_ok is False), ("full-training acceptance on val_selection", va is not None and not va["ok"])) if bad]
    if rejected:
        decision = "REJECTED"
    elif smartphone_evidence and hard_negative_evidence and not missing:
        decision = "APPROVED FOR FURTHER VALIDATION"
    else:
        decision = "EXPERIMENTAL - LIMITED DOMAIN IMPROVEMENT"
    return {"decision": decision, "guards_held": held, "guards_held_count": f"{n_held}/8", "guards_by_config": guards, "resources": res, "resources_ok": res_ok,
            "pio_test_guard_ok": pio_ok, "parity_ok": parity_ok, "val_acceptance": va, "rejection_reasons": reasons, "evidence_missing_for_decision": missing,
            "smartphone_evidence_supplied": smartphone_evidence, "hard_negative_evidence_supplied": hard_negative_evidence,
            "note": "Decision follows training/gel_v2/selection_rule.yaml verbatim; with no smartphone/equipment evidence the best attainable decision is LIMITED DOMAIN."}


def three_way_visuals(dumps, frozen):
    ra = {l: {r["file"]: r for r in dumps[(l, "test")]["runs"]["raw/0.5"]} for l in LABELS}
    files = sorted(ra["gel_v2"])
    thr = 0.5

    def f1_of(l, f):
        r = ra[l][f]
        gt, pred, conf = np.array(r["gt"], float).reshape(-1, 4), np.array(r["pred"], float).reshape(-1, 4), np.array(r["conf"], float)
        tp, used, dup = pm.match(pred[conf >= thr], conf[conf >= thr], gt, 0.5)
        n_tp, n_fp = int(tp.sum()), int((~tp & ~dup).sum())
        return 2 * n_tp / max(2 * n_tp + n_fp + (len(gt) - n_tp), 1)
    scored = sorted(files, key=lambda f: f1_of("gel_v2", f) - f1_of("pio_v1", f))
    picks = {"v2_worse_than_v1": scored[:3], "v2_better_than_v1": scored[::-1][:3], "seeded_random": __import__("random").Random(11).sample(files, 5),
             "empty_label_frames": [f for f in files if not ra["gel_v2"][f]["gt"]][:3],
             "five_or_six_birds": [f for f in files if len(ra["gel_v2"][f]["gt"]) in (5, 6)][:4]}
    vdir = os.path.join(OUT, "visual_errors")
    os.makedirs(vdir, exist_ok=True)
    open(os.path.join(vdir, ".gitignore"), "w").write("*.jpg\n*.png\n")
    index = {}
    for cat, items in picks.items():
        for f in items:
            im = cv2.imread(os.path.join(egm.GEL, f), cv2.IMREAD_COLOR)
            panels = []
            for l in LABELS:
                r = ra[l][f]
                panels.append(egm.draw(im, np.array(r["gt"], float).reshape(-1, 4), np.array(r["pred"], float).reshape(-1, 4), np.array(r["conf"], float), thr, l))
            sheet = np.hstack(panels)
            sheet = cv2.resize(sheet, (sheet.shape[1] // 2, sheet.shape[0] // 2), interpolation=cv2.INTER_AREA)
            name = f"{cat}__{os.path.basename(f)[:36]}.jpg"
            cv2.imwrite(os.path.join(vdir, name), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
            index.setdefault(cat, []).append({"image": name, "source": f, "f1": {l: round(f1_of(l, f), 3) for l in LABELS}})
    json.dump({"legend": "panels: original | PIO V1 | GEL V2; raw mode conf>=0.5; green GT found, red GT missed, blue ok, magenta false positive, yellow duplicate. "
                         "Categories are rule-based or seeded-random, not hand-picked.", "pictures": index}, open(os.path.join(vdir, "index.json"), "w"), indent=1)


def report(_):
    frozen = json.load(open(os.path.join(OUT, "frozen_config.json"), encoding="utf-8"))
    if frozen.get("rule_file_sha256") != sha(RULE):
        print("WARNING: selection_rule.yaml changed after the thresholds were frozen.", file=sys.stderr)
    egm.stage_visuals = lambda *a, **k: 0                          # egm's 2-model visuals are replaced by the 3-way ones below
    egm.stage_report(argparse.Namespace(labels=LABELS))
    dumps = {(l, role): json.load(open(os.path.join(OUT, "dumps", f"{l}_{role}.json"), encoding="utf-8")) for l in LABELS for role in ("dev", "test")}
    for l in LABELS:
        if dumps[(l, "test")]["model"]["active"]["mode"] != ("legacy" if l == "original" else "candidate"):
            raise SystemExit(f"{l}: dump was not produced by the intended detector (silent fallback?)")
    three_way_visuals(dumps, frozen)
    m = {l: metrics_for(l, frozen, dumps) for l in LABELS}
    pio = json.load(open(os.path.join(OUT, "pio_test.json"))) if os.path.exists(os.path.join(OUT, "pio_test.json")) else None
    verdict = decide(m, dumps, pio, rule())
    verdict["rule_sha256"] = sha(RULE)
    verdict["model_sha256"] = {l: dumps[(l, "test")]["model"]["sha256"] for l in LABELS}
    json.dump({"verdict": verdict, "metrics_test": m, "pio_test": pio}, open(os.path.join(OUT, "verdict.json"), "w"), indent=2, default=float)
    lines = ["# GEL V2 three-model evaluation (generated by scripts/evaluate_gel_v2.py)", "",
             f"Decision: **{verdict['decision']}**  | guards held {verdict['guards_held_count']} | rule sha256 `{verdict['rule_sha256'][:16]}`", "",
             "| metric (GEL held-out TEST, 150 imgs, production mode) | original | PIO V1 | GEL V2 |", "|---|---|---|---|"]
    for cfg in ("frozen", "default"):
        for k in ("precision", "recall", "f1", "mAP50", "mAP50_95", "exact_all", "exact_1to6", "mae", "bias", "fp", "missed", "dups", "false_over", "over_detected", "empty_hits"):
            lines.append(f"| {k} ({cfg} thresholds) | " + " | ".join(("n/a" if m[l][cfg][k] is None else f"{m[l][cfg][k]:.3f}" if isinstance(m[l][cfg][k], float) else str(m[l][cfg][k])) for l in LABELS) + " |")
    lines += ["", "Latency / memory / size come from the dumps (`dumps/*_test.json`): see verdict.json -> resources.", "", "Honest scope: overhead GEL only; no smartphone evidence."]
    open(os.path.join(OUT, "GEL_V2_EVALUATION.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(json.dumps({k: verdict[k] for k in ("decision", "guards_held_count", "resources_ok", "pio_test_guard_ok", "parity_ok", "rejection_reasons")}, indent=1))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="stage", required=True)
    r = sub.add_parser("run")
    r.add_argument("--role", required=True, choices=["dev", "test"])
    r.add_argument("--candidate-path", required=True)
    r.add_argument("--label", required=True, choices=["pio_v1", "gel_v2"])
    r.add_argument("--limit", type=int, default=0)
    for n in ("setup", "freeze", "pio-test", "report"):
        sub.add_parser(n)
    a = ap.parse_args()
    return {"setup": setup, "run": run, "freeze": freeze, "pio-test": pio_test, "report": report}[a.stage](a)


if __name__ == "__main__":
    raise SystemExit(main())
