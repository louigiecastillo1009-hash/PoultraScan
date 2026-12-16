"""Analysis of the cached recovery study (reads docs/recovery/dumps/*.json written by evaluate_recovery.py; runs no model).

  python scripts/analyze_recovery.py        -> docs/recovery/analysis.json, analysis_tables.md, verdict.json

Order of work (mirrors docs/recovery/acceptance_criteria.yaml, which is frozen and hashed into the output):
  1 complementarity (labelled pools, production-style threshold 0.5)         -- descriptive, no selection
  2 trigger / candidate-confidence / fusion selection on the DEVELOPMENT pool only (GEL dev + PIO val crops)
  3 every strategy scored on dev and on the FINAL pool (previously inspected research benchmarks), per domain
  4 side-view / false-positive guard on the diagnostic set (AI-read counts, not human-verified)
  5 verdict against the frozen criteria
Ground truth is used only to SCORE. No strategy reads it.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import random
import sys

import cv2
import numpy as np
import yaml

sys.path.insert(0, os.path.dirname(__file__))
import pio_metrics as pm  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DUMPS = os.path.join(BACKEND, "docs", "recovery", "dumps")
OUT = os.path.join(BACKEND, "docs", "recovery")
CRIT_PATH = os.path.join(OUT, "acceptance_criteria.yaml")
CRIT = yaml.safe_load(open(CRIT_PATH, encoding="utf-8"))["criteria"]
MODELS = ["original", "pio_v1", "gel_v2"]
POOLS = {"dev": ["gel_dev", "pio_dev"], "final": ["gel_final", "pio_final"]}
CONF = 0.5
LOAD_MS = 500.0          # PLACEHOLDER used only when resources.json (scripts/measure_recovery_resources.py) is absent
RES_PATH = os.path.join(os.path.dirname(CRIT_PATH), "resources.json")
RESOURCES = json.load(open(RES_PATH)) if os.path.exists(RES_PATH) else None
if RESOURCES and RESOURCES.get("lazy", {}).get("candidate_cold_load_ms"):
    LOAD_MS = float(RESOURCES["lazy"]["candidate_cold_load_ms"])      # measured cold session load; the frozen thresholds are unchanged


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load():
    d = {}
    for m in MODELS:
        for pool in ("gel_dev", "gel_final", "pio_dev", "pio_final", "diag"):
            d[(m, pool)] = json.load(open(os.path.join(DUMPS, f"{m}_{pool}.json"), encoding="utf-8"))
    return d


def arr(x):
    return np.array(x, float).reshape(-1, 5) if len(x) else np.zeros((0, 5))


def score_img(pred, gt):
    """pred (n,5) already thresholded; gt list of xyxy. -> dict with tp mask, matched gt mask, fp, dup"""
    g = np.array(gt, float).reshape(-1, 4)
    if len(pred) == 0:
        return {"tp": np.zeros(0, bool), "used": np.zeros(len(g), bool), "dup": np.zeros(0, bool)}
    tp, used, dup = pm.match(pred[:, :4], pred[:, 4], g, 0.5)
    return {"tp": tp, "used": used, "dup": dup}


# --------------------------------------------------------------------------------------------- strategy builders
def key(b):
    return tuple(round(float(v), 1) for v in b[:4])


def base_boxes(rec):
    r = arr(rec["raw"])
    return r[r[:, 4] >= CONF]


def iou_cont(a, b):
    iw = min(a[2], b[2]) - max(a[0], b[0]); ih = min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0, 0.0
    inter = iw * ih
    aa = (a[2] - a[0]) * (a[3] - a[1]); bb = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (aa + bb - inter + 1e-9), inter / (min(aa, bb) + 1e-9)


def fuse_append(base, cand):
    out = [b for b in base]
    for c in cand:
        if all(not (iou_cont(k, c)[0] >= 0.3 or iou_cont(k, c)[1] >= 0.85) for k in out):
            out.append(c)
    return np.array(out, float).reshape(-1, 5)


def nms_idx(boxes, thr):
    order = np.argsort(-boxes[:, 4]); keep = []
    for i in order:
        if all(iou_cont(boxes[j], boxes[i])[0] <= thr for j in keep):
            keep.append(i)
    return keep


def fuse_hard_nms(base, cand):
    u = np.vstack([np.array(base).reshape(-1, 5), np.array(cand).reshape(-1, 5)]) if len(base) + len(cand) else np.zeros((0, 5))
    return u[nms_idx(u, 0.5)] if len(u) else u


def fuse_soft_nms(base, cand, sigma=0.5, keep_thr=0.4):
    u = np.vstack([np.array(base).reshape(-1, 5), np.array(cand).reshape(-1, 5)]).copy() if len(base) + len(cand) else np.zeros((0, 5))
    kept = []
    while len(u):
        i = int(np.argmax(u[:, 4])); top = u[i].copy(); u = np.delete(u, i, 0)
        if top[4] < keep_thr:
            break
        kept.append(top)
        for j in range(len(u)):
            u[j, 4] *= np.exp(-(iou_cont(top, u[j])[0] ** 2) / sigma)
    return np.array(kept, float).reshape(-1, 5)


def fuse_wbf(base, cand, iou_thr=0.55, keep_thr=0.35):
    items = [(b, 0) for b in np.array(base).reshape(-1, 5)] + [(c, 1) for c in np.array(cand).reshape(-1, 5)]
    items.sort(key=lambda t: -t[0][4]); clusters = []
    for b, src in items:
        for cl in clusters:
            if iou_cont(cl["fused"], b)[0] >= iou_thr and all(s != src for _, s in cl["m"]):
                cl["m"].append((b, src)); w = np.array([x[4] for x, _ in cl["m"]]); cl["fused"][:4] = (np.array([x[:4] for x, _ in cl["m"]]) * w[:, None]).sum(0) / w.sum(); break
        else:
            clusters.append({"m": [(b, src)], "fused": b.copy()})
    out = []
    for cl in clusters:
        confs = [x[4] for x, _ in cl["m"]]; s = float(np.mean(confs)) * min(len(cl["m"]), 2) / 2.0
        if s >= keep_thr:
            f = cl["fused"].copy(); f[4] = s; out.append(f)
    return np.array(out, float).reshape(-1, 5)


FUSIONS = {"append_nonoverlap": fuse_append, "union_hard_nms": fuse_hard_nms, "union_soft_nms": fuse_soft_nms, "wbf": fuse_wbf}
TRIGGERS = {"no_detections": lambda s: "no_detections" in s, "weak_candidates": lambda s: "weak_candidates" in s,
            "small_boxes": lambda s: "small_boxes" in s, "crowded": lambda s: "crowded" in s,
            "no_det_or_weak": lambda s: "no_detections" in s or "weak_candidates" in s,
            "any_signal_except_group_limit": lambda s: bool([x for x in s if x != "at_group_limit"]),
            "at_group_limit": lambda s: "at_group_limit" in s}


def strategy_boxes(strategy, rec_o, rec_c=None, trig=None, tc=None, fusion=None):
    """-> (boxes, extra_ms, invoked, candidate_invoked). No ground truth is read here."""
    base = base_boxes(rec_o)
    if strategy == "A":
        return base, 0.0, False, False
    if strategy == "B":
        return arr(rec_o["B"]["boxes"]), rec_o["B"]["ms"], rec_o["B"]["info"]["triggered"], False
    if strategy == "C":
        return arr(rec_o["C"]["boxes"]), rec_o["C"]["ms"], rec_o["C"]["info"]["crops"] > 0, False
    # candidate-assisted: trigger decided from the ORIGINAL's own evidence
    if TRIGGERS[trig](rec_o["signals"]):
        cand = arr(rec_c["raw"]); cand = cand[cand[:, 4] >= tc]
        return FUSIONS[fusion](base, cand), rec_c["ms_standard"] + LOAD_MS, True, True
    return base, 0.0, False, False


# --------------------------------------------------------------------------------------------- metrics
def evaluate(rows):
    """rows: list of dict(gt, boxes(Nx5), base(Nx5), ms, invoked, cand_invoked, group) -> metrics dict (scanner-relevant <=6 and over-limit separately)."""
    sc = [r for r in rows if len(r["gt"]) <= 6]
    over = [r for r in rows if len(r["gt"]) > 6]
    tp = fp = missed = dups = recovered = wrong_added = fp_base = 0
    exact_n = exact_k = 0; abs_err = []; false_over = 0; n1_6 = 0; empty_n = empty_hit = 0
    for r in sc:
        s = score_img(r["boxes"], r["gt"]); sb = score_img(r["base"], r["gt"])
        t = int(s["tp"].sum()); f = int((~s["tp"] & ~s["dup"]).sum()); d = int(s["dup"].sum())
        tp += t; fp += f; dups += d; missed += len(r["gt"]) - t
        recovered += int((s["used"] & ~sb["used"]).sum())
        fp_base += int((~sb["tp"] & ~sb["dup"]).sum())
        added = [i for i, b in enumerate(r["boxes"]) if key(b) not in {key(x) for x in r["base"]}]
        wrong_added += sum(1 for i in added if not s["tp"][i])
        n = len(r["gt"]); p = len(r["boxes"]); abs_err.append(abs(p - n))
        if n >= 1:
            n1_6 += 1; exact_n += 1; exact_k += int(p == n); false_over += int(p > 6)
        else:
            empty_n += 1; empty_hit += int(p > 0)
    over_hits = sum(1 for r in over if len(r["boxes"]) > 6)
    prec = tp / max(tp + fp, 1); rec = tp / max(tp + missed, 1)
    ms = np.array([r["ms"] for r in rows]); added_ms = np.array([r["added_ms"] for r in rows])
    return {"images": len(rows), "images_0to6": len(sc), "images_over6": len(over), "tp": tp, "fp": fp, "missed": missed, "duplicates": dups, "precision": prec, "recall": rec,
            "f1": 2 * prec * rec / max(prec + rec, 1e-9), "exact_1to6": exact_k / max(exact_n, 1), "mae_0to6": float(np.mean(abs_err)) if abs_err else None,
            "fp_per_image": fp / max(len(sc), 1), "false_over_1to6": false_over / max(n1_6, 1), "over_limit_detection": (over_hits / len(over)) if over else None,
            "empty_with_detection": f"{empty_hit}/{empty_n}", "empty_hit": empty_hit, "recovered_birds": recovered, "added_boxes_wrong": wrong_added, "fp_base": fp_base,
            "invocation_rate": float(np.mean([r["invoked"] for r in rows])), "candidate_invocation_rate": float(np.mean([r["cand_invoked"] for r in rows])),
            "latency_median_ms": float(np.median(ms)), "latency_p95_ms": float(np.percentile(ms, 95)), "mean_added_ms": float(added_ms.mean())}


def build_rows(d, pools, strategy, cand=None, **kw):
    rows = []
    for pool in pools:
        ro = d[("original", pool)]["records"]
        rc = d[(cand, pool)]["records"] if cand else [None] * len(ro)
        for a, c in zip(ro, rc):
            boxes, extra, inv, cinv = strategy_boxes(strategy, a, c, **kw)
            rows.append({"gt": a["gt"], "boxes": boxes, "base": base_boxes(a), "ms": a["ms_standard"] + extra, "added_ms": extra, "invoked": inv, "cand_invoked": cinv,
                         "group": (pool, a["file"])})
    return rows


def cluster_id(file):
    b = os.path.basename(file)
    if b.startswith("D_"):
        return "gel_" + "_".join(b.split("_")[1:3])
    return "pio_" + b.split("__c")[0]


def boot_diff(rows_s, rows_a, field, n=1500, seed=3):
    """cluster bootstrap (camera-day / source photograph) of metric(strategy) - metric(A)"""
    by = {}
    for i, r in enumerate(rows_s):
        by.setdefault(cluster_id(r["group"][1]), []).append(i)
    ids = sorted(by); rng = random.Random(seed); vals = []
    for _ in range(n):
        idx = [i for c in (rng.choice(ids) for _ in ids) for i in by[c]]
        a = evaluate([rows_s[i] for i in idx]); b = evaluate([rows_a[i] for i in idx])
        vals.append(a[field] - b[field])
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


# --------------------------------------------------------------------------------------------- complementarity
def complementarity(d):
    out = {}
    for pool in ("gel_dev", "gel_final", "pio_dev", "pio_final"):
        recs = {m: d[(m, pool)]["records"] for m in MODELS}
        cats = {}; fp_new = {"pio_v1": 0, "gel_v2": 0}; fp_tot = {m: 0 for m in MODELS}; gt_total = 0; by_group = {}
        for i in range(len(recs["original"])):
            gt = recs["original"][i]["gt"]
            if not gt:
                for m in MODELS:
                    fp_tot[m] += int((base_boxes(recs[m][i])[:, 4] >= CONF).sum())
                continue
            sc = {m: score_img(base_boxes(recs[m][i]), gt) for m in MODELS}
            for m in MODELS:
                fp_tot[m] += int((~sc[m]["tp"] & ~sc[m]["dup"]).sum())
            ob = base_boxes(recs["original"][i]); ofp = [b for b, t, du in zip(ob, sc["original"]["tp"], sc["original"]["dup"]) if not t and not du]
            for m in ("pio_v1", "gel_v2"):
                cb = base_boxes(recs[m][i])
                for b, t, du in zip(cb, sc[m]["tp"], sc[m]["dup"]):
                    if not t and not du and not any(iou_cont(b, o)[0] >= 0.5 for o in ofp):
                        fp_new[m] += 1
            n = len(gt); grp = str(n) if n <= 6 else ">6"
            for g in range(n):
                tag = "".join(c for c, m in zip("OPG", MODELS) if sc[m]["used"][g]) or "none"
                cats[tag] = cats.get(tag, 0) + 1
                by_group.setdefault(grp, {}); by_group[grp][tag] = by_group[grp].get(tag, 0) + 1
            gt_total += n
        det = {m: sum(v for k, v in cats.items() if m[0].upper() in k.replace("none", "")) for m in ("original",)}
        o = sum(v for k, v in cats.items() if "O" in k); p = sum(v for k, v in cats.items() if "P" in k); g = sum(v for k, v in cats.items() if "G" in k)
        union = sum(v for k, v in cats.items() if k != "none")
        out[pool] = {"gt_birds": gt_total, "membership": dict(sorted(cats.items())), "found_by": {"original": o, "pio_v1": p, "gel_v2": g},
                     "recall": {"original": o / gt_total, "pio_v1": p / gt_total, "gel_v2": g / gt_total},
                     "oracle_union_recall": union / gt_total, "oracle_original_plus_gel": sum(v for k, v in cats.items() if "O" in k or "G" in k) / gt_total,
                     "oracle_original_plus_pio": sum(v for k, v in cats.items() if "O" in k or "P" in k) / gt_total,
                     "missed_by_original_found_by_pio_v1": sum(v for k, v in cats.items() if "O" not in k and "P" in k), "missed_by_original_found_by_gel_v2": sum(v for k, v in cats.items() if "O" not in k and "G" in k),
                     "found_only_by_original": cats.get("O", 0), "none_found": cats.get("none", 0),
                     "new_false_positives_vs_original": fp_new, "false_positives_total": fp_tot, "by_group": by_group,
                     "note": "oracle = uses ground truth to say which model found which bird; an UPPER BOUND, not an achievable automated result"}
    return out


# --------------------------------------------------------------------------------------------- diagnostic guard
def diag_guard(d, cfgs):
    labels = json.load(open(os.path.join(BACKEND, "research_local", "recognition_eval", "labels.json"), encoding="utf-8"))
    ro = d[("original", "diag")]["records"]
    nonchick = ("empty_scenes", "equipment_objects", "humans"); out = {}
    def cat(f):
        return f.split("recognition_eval/")[1].split("/")[0] if "recognition_eval/" in f else f.split("/")[-2]
    for name, (strategy, cand, kw) in cfgs.items():
        added_noncat = 0; delta_exact = 0; n_ch = 0; exact_a = exact_s = 0
        rc = d[(cand, "diag")]["records"] if cand else [None] * len(ro)
        for a, c in zip(ro, rc):
            lab = labels.get("/".join(a["file"].split("/")[-2:]), {}).get("chickens")
            boxes, *_ = strategy_boxes(strategy, a, c, **kw); base = base_boxes(a); k = cat(a["file"])
            if k in nonchick and len(boxes) > len(base):
                added_noncat += 1
            if k not in nonchick and lab is not None:
                n_ch += 1; exact_a += int(len(base) == lab); exact_s += int(len(boxes) == lab)
        out[name] = {"non_chicken_images_with_added_detections": added_noncat, "chicken_images": n_ch, "exact_agreement_A": exact_a / max(n_ch, 1), "exact_agreement_strategy": exact_s / max(n_ch, 1),
                     "agreement_change_points": 100 * (exact_s - exact_a) / max(n_ch, 1)}
    return out


def main():
    d = load()
    res = {"criteria_sha256": sha(CRIT_PATH), "model_sha256": {m: d[(m, "gel_dev")]["sha256"] for m in MODELS}}
    res["complementarity"] = complementarity(d)
    # ---------------- selection on DEV only
    dev_rows_A = build_rows(d, POOLS["dev"], "A")
    A_dev = evaluate(dev_rows_A)
    sel_table = []
    for cand in ("pio_v1", "gel_v2"):
        for trig, tc, fus in itertools.product(TRIGGERS, (0.5, 0.6, 0.7), FUSIONS):
            rows = build_rows(d, POOLS["dev"], "D", cand=cand, trig=trig, tc=tc, fusion=fus)
            m = evaluate(rows)
            sel_table.append({"cand": cand, "trigger": trig, "tc": tc, "fusion": fus, "firing_rate": m["candidate_invocation_rate"], "recovered": m["recovered_birds"], "wrong_added": m["added_boxes_wrong"],
                              "objective": m["recovered_birds"] - 2 * m["added_boxes_wrong"], "dups": m["duplicates"], "recall": m["recall"], "precision": m["precision"], "exact": m["exact_1to6"]})
    res["dev_selection_table"] = sel_table
    chosen = {}
    for cand in ("pio_v1", "gel_v2"):
        ok = [t for t in sel_table if t["cand"] == cand and t["firing_rate"] <= 0.40 and t["trigger"] != "always"]
        chosen[cand] = max(ok, key=lambda t: (t["objective"], -t["firing_rate"])) if ok else None
    res["dev_selected"] = chosen
    # ---------------- strategies on dev and final
    strategies = {"A": ("A", None, {}), "B": ("B", None, {}), "C": ("C", None, {})}
    for cand, tag in (("gel_v2", "D"), ("pio_v1", "E")):
        c = chosen[cand]
        if c:
            strategies[tag] = ("D", cand, {"trig": c["trigger"], "tc": c["tc"], "fusion": c["fusion"]})
    res["strategies"] = {}
    for role, pools in POOLS.items():
        res["strategies"][role] = {}
        for dom in ("all", "gel", "pio"):
            pl = pools if dom == "all" else [p for p in pools if p.startswith(dom)]
            rowsA = build_rows(d, pl, "A")
            res["strategies"][role][dom] = {}
            for name, (st, cand, kw) in strategies.items():
                rows = build_rows(d, pl, st, cand=cand, **kw)
                m = evaluate(rows)
                if name != "A" and dom != "all":
                    m["ci95_missed_diff"] = boot_diff(rows, rowsA, "missed", n=300)
                    m["ci95_exact_diff"] = boot_diff(rows, rowsA, "exact_1to6", n=300)
                res["strategies"][role][dom][name] = m
    # oracle references on dev+final: best-of-three per image is NOT an automated strategy; reported in complementarity only
    res["strategy_defs"] = {k: {"strategy": v[0], "candidate": v[1], **v[2]} for k, v in strategies.items()}
    res["diag_guard"] = diag_guard(d, {k: v for k, v in strategies.items() if k in ("A", "B", "C", "D", "E")})
    # ---------------- verdict
    verdict = {}
    for name in strategies:
        if name == "A":
            continue
        per = {}
        for role in ("dev", "final"):
            for dom in ("gel", "pio"):
                a = res["strategies"][role][dom]["A"]; s = res["strategies"][role][dom][name]
                chk = {"C1_missed_reduction": (a["missed"] - s["missed"]) / max(a["missed"], 1) >= CRIT["C1_missed_birds_1to6_images_relative_reduction_min"],
                       "C2_exact_gain": 100 * (s["exact_1to6"] - a["exact_1to6"]) >= CRIT["C2_exact_count_1to6_min_gain_points"],
                       "C3_precision": a["precision"] - s["precision"] <= CRIT["C3_precision_max_drop"],
                       "C3b_fp_per_image": s["fp_per_image"] - a["fp_per_image"] <= CRIT["C3b_false_positives_per_image_max_increase"],
                       "C4_duplicates": s["duplicates"] - a["duplicates"] <= CRIT["C4_duplicates_max_increase_count"],
                       "C5_false_over": 100 * (s["false_over_1to6"] - a["false_over_1to6"]) <= CRIT["C5_false_over_limit_alarm_on_1to6_max_increase_points"],
                       "C5b_over_limit": True if s["over_limit_detection"] is None else (s["over_limit_detection"] - a["over_limit_detection"]) >= CRIT["C5b_over_limit_detection_min_vs_A"],
                       "C6_empty": s["empty_hit"] - a["empty_hit"] <= CRIT["C6_empty_images_with_detection_max_increase"],
                       "C7_mean_added_latency": s["mean_added_ms"] <= CRIT["C7_mean_added_latency_ms_max"],
                       "C7b_p95_ratio": s["latency_p95_ms"] <= CRIT["C7b_p95_latency_max_ratio_vs_A"] * a["latency_p95_ms"],
                       "C7c_p95_abs": s["latency_p95_ms"] <= CRIT["C7c_p95_latency_max_ms"]}
                per[f"{role}/{dom}"] = chk
        g = res["diag_guard"][name]
        c9 = None
        if name in ("D", "E"):
            c9 = (g["non_chicken_images_with_added_detections"] <= CRIT["C9_side_view_guard"]["non_chicken_category_images_with_added_detections_max"]
                  and g["agreement_change_points"] >= -CRIT["C9_side_view_guard"]["chicken_category_exact_count_agreement_max_drop_points"])
        all_c1_c7 = all(all(v.values()) for v in per.values())
        def c8(n):
            if n not in ("D", "E") or not RESOURCES:
                return None if n in ("D", "E") else True        # original-only strategies load no second model
            base = RESOURCES["original"]["peak_rss_mb"]
            both = RESOURCES["both"]["peak_rss_mb"]; lazy = RESOURCES["lazy"]["peak_rss_mb"]
            lim = CRIT["C8_peak_process_rss_max_mb_above_A"]
            return {"limit_mb": lim, "resident_policy_above_A_mb": round(both - base, 1), "lazy_policy_above_A_mb": round(lazy - base, 1),
                    "passes_resident": both - base <= lim, "passes_lazy": lazy - base <= lim, "load_ms_used": LOAD_MS}
        verdict[name] = {"per_pool": per, "meets_C1_C7_everywhere": all_c1_c7, "C8_memory": c8(name), "C9_side_view_guard": c9}
    res["verdict_by_strategy"] = verdict
    json.dump(res, open(os.path.join(OUT, "analysis.json"), "w"), indent=1, default=float)
    print(json.dumps({"selected": chosen, "A_dev": {k: A_dev[k] for k in ("recall", "precision", "exact_1to6", "missed")}}, indent=1, default=float))
    for k, v in verdict.items():
        print(k, "C1-C7 everywhere:", v["meets_C1_C7_everywhere"], "C9:", v["C9_side_view_guard"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
