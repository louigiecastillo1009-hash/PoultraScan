"""Cross-domain benchmark of chicken detectors on the GEL overhead broiler dataset (research only; reads GEL, never writes to it).

Stages (each is a separate, resumable command; run from backend/):

  1. manifest   build a leakage-resistant evaluation manifest (camera-day + near-duplicate components, dev/test disjoint by group)
        python scripts/evaluate_gel_models.py manifest
  2. run        one detector per process (clean peak-memory numbers, no shared state). Fails loudly if the requested model did not load.
        python scripts/evaluate_gel_models.py run --role dev  --detector legacy    --label original
        python scripts/evaluate_gel_models.py run --role dev  --detector candidate --candidate-path models/candidates/poultryscan_pio_yolo_v1.onnx --label pio_v1
  3. freeze     choose each model's experimental thresholds from DEV dumps only and write frozen_config.json BEFORE any test run
        python scripts/evaluate_gel_models.py freeze
  4. run        --role test (refuses to run if frozen_config.json is missing)
  5. report     metrics, per-count tables, failure categories, csv/json, visual comparison images
        python scripts/evaluate_gel_models.py report

Inference is `scan_cv.detector.detect` (the application's own code path). "production" = application filters + the 50-box cap;
"raw" = the network's output with those filters switched off. Scoring reuses scripts/pio_metrics.py (one-to-one greedy IoU matching).
Nothing here changes a threshold, model, or production setting.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import hashlib
import json
import os
import platform
import random
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import pio_common as pc  # noqa: E402
import pio_metrics as pm  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GEL = os.path.join(BACKEND, "datasets", "GEL")
OUT = os.path.join(BACKEND, "docs", "gel", "model_comparison")
SPLITS = ("train", "valid", "test")
FLOOR = 0.03                      # lowest confidence kept in dumps (mAP curve starts here; documented limitation)
NEAR_DUP_HAMMING = 6              # same bound the GEL audit used (dHash 16x16 = 256 bits)
TUNE_NMS = (0.45, 0.5, 0.6, 0.7)
TUNE_CONF = (0.25, 0.35, 0.5, 0.6)
PRODUCTION = {"conf": 0.5, "nms_iou": 0.5}

# stratified quotas per ground-truth chicken count (images). Deliberately over-represents the 1-6 range PoultryScan targets.
BUCKETS = [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4", 4, 4), ("5", 5, 5), ("6", 6, 6),
           ("7-15", 7, 15), ("16-40", 16, 40), ("41-100", 41, 100), (">100", 101, 10 ** 9)]
QUOTA = {"dev": {"0": 6, "1": 10, "2": 10, "3": 10, "4": 10, "5": 10, "6": 10, "7-15": 14, "16-40": 14, "41-100": 14, ">100": 12},
         "test": {"0": 8, "1": 12, "2": 12, "3": 12, "4": 12, "5": 12, "6": 12, "7-15": 18, "16-40": 18, "41-100": 18, ">100": 16}}
PER_GROUP_CAP = 2


def bucket_of(n: int) -> str:
    return next(name for name, lo, hi in BUCKETS if lo <= n <= hi)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rss_mb() -> float:
    try:
        import psutil
        return psutil.Process().memory_info().rss / 1048576
    except Exception:  # noqa: BLE001
        return float("nan")


def dhash256(img) -> int:
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (17, 16), interpolation=cv2.INTER_AREA)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


# ------------------------------------------------------------------------------------------------ manifest
class DSU:
    def __init__(self):
        self.p: dict = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


def stage_manifest(args) -> int:
    rows = []
    t0 = time.time()
    for split in SPLITS:
        idir, ldir = os.path.join(GEL, split, "images"), os.path.join(GEL, split, "labels")
        for name in pc.list_images(idir):
            stem = os.path.splitext(name)[0]
            rep = pc.read_label_file(os.path.join(ldir, stem + ".txt"))
            mm = re.match(r"^rpi_(\d{8})_(\d{4})_cam_(\d+)_", name, re.I)
            cam_day = f"cam{mm.group(3)}_{mm.group(1)}" if mm else f"unparsed_{stem[:24]}"
            rows.append({"orig_split": split, "file": f"{split}/images/{name}", "camera_day": cam_day,
                         "count": len(rep.rows), "label_problems": len(rep.problems) + rep.duplicates})
    print(f"indexed {len(rows)} images in {time.time() - t0:.0f}s; hashing for near duplicates ...")
    dsu = DSU()
    hashes = {}
    for i, r in enumerate(rows):
        img = cv2.imread(os.path.join(GEL, r["file"]), cv2.IMREAD_COLOR)
        hashes[r["file"]] = dhash256(img)
        r["sha256"] = sha256_file(os.path.join(GEL, r["file"]))
        dsu.union(r["camera_day"], r["camera_day"])
        if (i + 1) % 500 == 0:
            print(f"  hashed {i + 1}/{len(rows)}")
    by_sha: dict = {}
    for r in rows:
        if r["sha256"] in by_sha:                      # byte-identical file: same component
            dsu.union(by_sha[r["sha256"]]["camera_day"], r["camera_day"])
        by_sha.setdefault(r["sha256"], r)
    buckets: dict = {}
    for r in rows:
        buckets.setdefault(hashes[r["file"]] >> 200, []).append(r)
    near_pairs = 0
    for b in buckets.values():
        for i in range(len(b)):
            for j in range(i + 1, len(b)):
                if bin(hashes[b[i]["file"]] ^ hashes[b[j]["file"]]).count("1") <= NEAR_DUP_HAMMING:
                    near_pairs += 1
                    dsu.union(b[i]["camera_day"], b[j]["camera_day"])
    for r in rows:
        r["component"] = dsu.find(r["camera_day"])
    comps = sorted({r["component"] for r in rows})
    rng = random.Random(args.seed)
    shuffled = comps[:]
    rng.shuffle(shuffled)
    half = len(shuffled) // 2
    role_of = {c: ("dev" if i < half else "test") for i, c in enumerate(shuffled)}
    for r in rows:
        r["pool"] = role_of[r["component"]]
        r["bucket"] = bucket_of(r["count"])
    # stratified, group-capped selection per pool
    chosen, shortfall = [], {}
    for pool in ("dev", "test"):
        pool_rows = [r for r in rows if r["pool"] == pool and r["label_problems"] == 0]
        rng.shuffle(pool_rows)
        used_per_group: dict = {}
        for name, _, _ in BUCKETS:
            want = QUOTA[pool][name]
            got = 0
            for r in pool_rows:
                if r["bucket"] != name or got >= want:
                    continue
                if used_per_group.get(r["camera_day"], 0) >= PER_GROUP_CAP:
                    continue
                used_per_group[r["camera_day"]] = used_per_group.get(r["camera_day"], 0) + 1
                chosen.append(dict(r, role=pool))
                got += 1
            if got < want:
                shortfall[f"{pool}/{name}"] = {"wanted": want, "got": got}
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "eval_manifest.csv")
    cols = ["role", "file", "orig_split", "camera_day", "component", "count", "bucket", "sha256"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(chosen)
    dev_c = {r["component"] for r in chosen if r["role"] == "dev"}
    test_c = {r["component"] for r in chosen if r["role"] == "test"}
    dev_g = {r["camera_day"] for r in chosen if r["role"] == "dev"}
    test_g = {r["camera_day"] for r in chosen if r["role"] == "test"}
    info = {"seed": args.seed, "images_indexed": len(rows), "near_duplicate_pairs_found": near_pairs, "near_dup_hamming_max": NEAR_DUP_HAMMING,
            "components": len(comps), "camera_days": len({r["camera_day"] for r in rows}),
            "largest_component_images": max(sum(1 for r in rows if r["component"] == c) for c in comps),
            "selected": {"dev": sum(r["role"] == "dev" for r in chosen), "test": sum(r["role"] == "test" for r in chosen)},
            "selected_groups": {"dev_camera_days": len(dev_g), "test_camera_days": len(test_g),
                                "dev_components": len(dev_c), "test_components": len(test_c)},
            "component_overlap_dev_test": len(dev_c & test_c), "camera_day_overlap_dev_test": len(dev_g & test_g),
            "orig_split_mix": {role: {s: sum(1 for r in chosen if r["role"] == role and r["orig_split"] == s) for s in SPLITS} for role in ("dev", "test")},
            "per_group_cap": PER_GROUP_CAP, "quota": QUOTA, "shortfall": shortfall, "manifest_sha256": sha256_file(path),
            "note": "Pools are split by connected component (camera-day + near-duplicate + exact-duplicate links), so no related frames sit on both sides. "
                    "The official GEL splits are recorded in orig_split for provenance and were NOT used for selection."}
    with open(os.path.join(OUT, "eval_manifest_info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=2)
    print(json.dumps(info, indent=1))
    return 0


def read_manifest(role: str) -> list[dict]:
    with open(os.path.join(OUT, "eval_manifest.csv"), encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["role"] == role]


# ------------------------------------------------------------------------------------------------ inference
def load_gt(stem_path: str, w: int, h: int) -> np.ndarray:
    rep = pc.read_label_file(stem_path)
    return np.array([[(xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h]
                     for _, xc, yc, bw, bh in rep.rows], dtype=float).reshape(-1, 4)


def make_params(mode: str, nms_iou: float):
    from scan_cv.config import ScanParams
    base = dataclasses.replace(ScanParams(), nms_iou=nms_iou, min_confidence=FLOOR)
    if mode == "raw":
        return dataclasses.replace(base, min_box_side_fraction=1e-4, min_aspect=0.0, max_aspect=1e9,
                                   containment_suppress=2.0, max_detections=3000)
    return base


def stage_run(args) -> int:
    from scan_cv import detector
    if os.getenv("SCAN_DETECTOR_MODEL"):
        print("SCAN_DETECTOR_MODEL is set and would override selection; unset it.", file=sys.stderr)
        return 2
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_CANDIDATE_PATH", None)
    if args.detector == "candidate":
        if not args.candidate_path:
            print("--detector candidate needs --candidate-path", file=sys.stderr)
            return 2
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(args.candidate_path)
    detector.reset()
    try:
        detector._get_model()
    except Exception as exc:  # noqa: BLE001
        print(f"FAILED: detector could not load: {exc}", file=sys.stderr)
        return 3
    info = detector.model_info(with_hash=True)
    if info["mode"] != args.detector:
        print(f"FAILED EVALUATION: requested '{args.detector}' but active detector is '{info['mode']}' ({info.get('fallback_reason')}). "
              "Not a valid result.", file=sys.stderr)
        return 3
    model = detector._active["path"]
    frozen_path = os.path.join(OUT, "frozen_config.json")
    if args.role == "test":
        if not os.path.exists(frozen_path):
            print("Refusing to score the test pool: frozen_config.json is missing (run `freeze` on dev first).", file=sys.stderr)
            return 4
        frozen = json.load(open(frozen_path, encoding="utf-8"))
        if frozen["models"][args.label]["sha256"] != info["sha256"]:
            print("Frozen config was made for a different model file.", file=sys.stderr)
            return 4
        nms_values = sorted({PRODUCTION["nms_iou"], frozen["models"][args.label]["selected"]["nms_iou"]})
    else:
        nms_values = list(TUNE_NMS)
    rows = read_manifest(args.role)
    if args.limit:
        rows = rows[: args.limit]
    # warm-up (not timed) so the first call's lazy allocation does not distort latency
    detector.detect(np.full((640, 640, 3), 114, np.uint8), make_params("production", 0.5))
    dump = {"label": args.label, "role": args.role, "floor": FLOOR, "model": {"path": os.path.relpath(model, BACKEND), "sha256": info["sha256"],
            "size_mb": info["size_mb"], "input_size": detector._input_size, "output_layout": detector._layout, "class_index": detector._class_index,
            "active": info}, "environment": {"python": platform.python_version(), "machine": platform.machine(), "processor": platform.processor(),
            "onnx_threads": detector._threads()}, "runs": {}}
    latencies: dict = {}
    peak = rss_mb()
    t_start = time.time()
    for n_i, r in enumerate(rows, 1):
        im = cv2.imread(os.path.join(GEL, r["file"]), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        stem = os.path.splitext(os.path.basename(r["file"]))[0]
        gt = load_gt(os.path.join(GEL, r["file"].split("/")[0], "labels", stem + ".txt"), w, h)
        for mode in ("production", "raw"):
            for nms in nms_values:
                t0 = time.perf_counter()
                boxes = detector.detect(im, make_params(mode, nms))
                latencies.setdefault(f"{mode}/{nms}", []).append((time.perf_counter() - t0) * 1000)
                peak = max(peak, rss_mb())
                key = f"{mode}/{nms}"
                dump["runs"].setdefault(key, []).append({
                    "file": r["file"], "bucket": r["bucket"], "camera_day": r["camera_day"], "w": w, "h": h,
                    "gt": np.round(gt, 1).tolist(),
                    "pred": [[round(b["x1"], 1), round(b["y1"], 1), round(b["x2"], 1), round(b["y2"], 1)] for b in boxes],
                    "conf": [round(b["confidence"], 4) for b in boxes]})
        if n_i % 20 == 0 or n_i == len(rows):
            print(f"[{args.label}/{args.role}] {n_i}/{len(rows)} images, {time.time() - t_start:.0f}s, rss {rss_mb():.0f} MB", flush=True)
    dump["latency_ms"] = {k: {"median": float(np.median(v)), "p95": float(np.percentile(v, 95)), "mean": float(np.mean(v)), "n": len(v)} for k, v in latencies.items()}
    dump["peak_rss_mb"] = round(peak, 1)
    dump["wall_seconds"] = round(time.time() - t_start, 1)
    os.makedirs(os.path.join(OUT, "dumps"), exist_ok=True)
    out = os.path.join(OUT, "dumps", f"{args.label}_{args.role}.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(dump, fh)
    print("wrote", out, f"({os.path.getsize(out) / 1048576:.1f} MB)")
    return 0


# ------------------------------------------------------------------------------------------------ scoring
def score(records: list[dict], conf_thr: float) -> dict:
    imgs, pairs = [], []
    for r in records:
        pred = np.array(r["pred"], float).reshape(-1, 4)
        conf = np.array(r["conf"], float)
        imgs.append({"pred": pred, "conf": conf, "gt": np.array(r["gt"], float).reshape(-1, 4)})
        pairs.append((len(r["gt"]), int((conf >= conf_thr).sum())))
    det = pm.detection_metrics(imgs, conf_thr)
    return {"detection": det, "counting": pm.counting_metrics(pairs), "by_count": pm.counting_by_actual(pairs), "over_limit": pm.over_limit_detection(pairs),
            "n_images": len(records)}


def stage_freeze(args) -> int:
    """Pick, per model, the (conf, nms) maximising dev F1 in PRODUCTION mode (tie-break: lower counting MAE). Nothing here sees test."""
    out = {"frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "rule": "maximise F1 @IoU0.5 on the DEV pool in production mode over conf x nms grid; tie-break lowest counting MAE; "
           "min_box_side_fraction, aspect limits and the 50-box cap stay at production values", "grid": {"conf": TUNE_CONF, "nms_iou": TUNE_NMS}, "models": {}}
    for label in args.labels:
        d = json.load(open(os.path.join(OUT, "dumps", f"{label}_dev.json"), encoding="utf-8"))
        best, table = None, []
        for nms in TUNE_NMS:
            for c in TUNE_CONF:
                s = score(d["runs"][f"production/{nms}"], c)
                row = {"conf": c, "nms_iou": nms, "f1": s["detection"]["f1"] or 0.0, "precision": s["detection"]["precision"], "recall": s["detection"]["recall"],
                       "mae": s["counting"]["mae"], "exact": s["counting"]["exact_count_accuracy"]}
                table.append(row)
                if best is None or (row["f1"], -row["mae"]) > (best["f1"], -best["mae"]):
                    best = row
        out["models"][label] = {"sha256": d["model"]["sha256"], "selected": best, "dev_grid": table}
        print(label, "selected", best)
    with open(os.path.join(OUT, "frozen_config.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    return 0


# ------------------------------------------------------------------------------------------------ failure analysis
def failure_categories(records: list[dict], conf_thr: float) -> dict:
    """Quantify where one-to-one matching fails. Categories are geometric facts about the GT / prediction, not guesses at cause."""
    miss = {"total": 0, "small(<5% frame side)": 0, "touching_border": 0, "overlapped(IoU>0 with another GT)": 0, "dense_neighbour(>=3 GT within 1.5 box widths)": 0, "isolated_large": 0}
    fp = {"total": 0, "touching_border": 0, "tiny(<3% frame side)": 0, "large(>15% frame side)": 0, "overlaps_matched_GT(IoU 0.1-0.5, mislocalised)": 0, "no_GT_nearby": 0}
    dup = 0
    for r in records:
        gt = np.array(r["gt"], float).reshape(-1, 4)
        pred = np.array(r["pred"], float).reshape(-1, 4)
        conf = np.array(r["conf"], float)
        keep = conf >= conf_thr
        pred, conf = pred[keep], conf[keep]
        tp, used, dup_flags = pm.match(pred, conf, gt, 0.5)
        dup += int(dup_flags.sum())
        W, H = r["w"], r["h"]
        gw, gh = gt[:, 2] - gt[:, 0], gt[:, 3] - gt[:, 1]
        cx, cy = (gt[:, 0] + gt[:, 2]) / 2, (gt[:, 1] + gt[:, 3]) / 2
        gg = pm.iou_matrix(gt, gt)
        np.fill_diagonal(gg, 0)
        for i in np.where(~used)[0]:
            miss["total"] += 1
            side = max(gw[i], gh[i]) / max(W, H)
            border = gt[i, 0] <= 2 or gt[i, 1] <= 2 or gt[i, 2] >= W - 2 or gt[i, 3] >= H - 2
            near = int((np.hypot(cx - cx[i], cy - cy[i]) < 1.5 * max(gw[i], gh[i])).sum()) - 1
            tagged = False
            if side < 0.05:
                miss["small(<5% frame side)"] += 1; tagged = True
            if border:
                miss["touching_border"] += 1; tagged = True
            if gg[i].max(initial=0) > 0:
                miss["overlapped(IoU>0 with another GT)"] += 1; tagged = True
            if near >= 3:
                miss["dense_neighbour(>=3 GT within 1.5 box widths)"] += 1; tagged = True
            if not tagged:
                miss["isolated_large"] += 1
        ious = pm.iou_matrix(pred, gt)
        for k in np.where(~tp & ~dup_flags)[0]:
            fp["total"] += 1
            p = pred[k]
            side = max(p[2] - p[0], p[3] - p[1]) / max(W, H)
            if p[0] <= 2 or p[1] <= 2 or p[2] >= W - 2 or p[3] >= H - 2:
                fp["touching_border"] += 1
            if side < 0.03:
                fp["tiny(<3% frame side)"] += 1
            if side > 0.15:
                fp["large(>15% frame side)"] += 1
            best = ious[k].max(initial=0) if len(gt) else 0
            if 0.1 <= best < 0.5:
                fp["overlaps_matched_GT(IoU 0.1-0.5, mislocalised)"] += 1
            if best < 0.1:
                fp["no_GT_nearby"] += 1
    return {"missed_gt": miss, "false_positives": fp, "duplicates": dup,
            "note": "categories overlap (a missed bird can be small AND on the border); counts are not exclusive"}


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    m = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(float(c - m), 3), round(float(c + m), 3)]


def stage_report(args) -> int:
    frozen = json.load(open(os.path.join(OUT, "frozen_config.json"), encoding="utf-8"))
    labels = args.labels
    dumps = {(l, role): json.load(open(os.path.join(OUT, "dumps", f"{l}_{role}.json"), encoding="utf-8")) for l in labels for role in ("dev", "test")}
    mani_info = json.load(open(os.path.join(OUT, "eval_manifest_info.json"), encoding="utf-8"))
    results = {"manifest": mani_info, "frozen_config": {l: frozen["models"][l]["selected"] for l in labels}, "models": {}, "configs": {}}
    flat = []
    for l in labels:
        sel = frozen["models"][l]["selected"]
        d_test = dumps[(l, "test")]
        results["models"][l] = {k: d_test["model"][k] for k in ("path", "sha256", "size_mb", "input_size", "output_layout", "class_index")}
        results["models"][l].update(environment=d_test["environment"], peak_rss_mb_test_run=d_test["peak_rss_mb"], wall_seconds_test_run=d_test["wall_seconds"])
        cfgs = {"default": {"conf": PRODUCTION["conf"], "nms_iou": PRODUCTION["nms_iou"]}, "selected": {"conf": sel["conf"], "nms_iou": sel["nms_iou"]}}
        for cname, cfg in cfgs.items():
            for mode in ("production", "raw"):
                key = f"{mode}/{cfg['nms_iou']}"
                for role in ("dev", "test"):
                    if role == "dev" and f"{mode}/{cfg['nms_iou']}" not in dumps[(l, "dev")]["runs"]:
                        continue
                    recs = dumps[(l, role)]["runs"][key]
                    s = score(recs, cfg["conf"])
                    lat = dumps[(l, role)]["latency_ms"][key]
                    sub16 = score([r for r in recs if r["bucket"] in ("1", "2", "3", "4", "5", "6")], cfg["conf"])
                    results["configs"].setdefault(l, {})[f"{cname}/{mode}/{role}"] = {"config": cfg, "all": s, "natural_1_to_6": sub16, "latency_ms": lat}
                    det, cnt = s["detection"], s["counting"]
                    flat.append({"model": l, "config": cname, "conf": cfg["conf"], "nms_iou": cfg["nms_iou"], "mode": mode, "role": role, "images": s["n_images"],
                                 "gt_chickens": det["gt_chickens"], "precision": det["precision"], "recall": det["recall"], "f1": det["f1"], "mAP50": det["mAP50"],
                                 "mAP50_95": det["mAP50_95"], "tp": det["true_positives"], "fp": det["false_positives"], "fn_missed": det["missed_chickens"],
                                 "duplicates": det["duplicate_detections"], "exact_count_acc": cnt["exact_count_accuracy"], "count_mae": cnt["mae"], "count_bias": cnt["bias"],
                                 "over6_detected": s["over_limit"]["over_limit_detected"], "false_over6": s["over_limit"]["false_over_limit_alarms"],
                                 "lat_median_ms": lat["median"], "lat_p95_ms": lat["p95"], "peak_rss_mb": dumps[(l, role)]["peak_rss_mb"], "model_mb": d_test["model"]["size_mb"]})
        recs = dumps[(l, "test")]["runs"][f"production/{PRODUCTION['nms_iou']}"]
        raw = dumps[(l, "test")]["runs"][f"raw/{PRODUCTION['nms_iou']}"]
        results["models"][l]["failure_categories_default_raw_test"] = failure_categories(raw, PRODUCTION["conf"])
        results["models"][l]["failure_categories_default_production_test"] = failure_categories(recs, PRODUCTION["conf"])
        # exact-count CI treating images as independent; groups are fewer, so this is optimistic about certainty
        ex = score(recs, PRODUCTION["conf"])["counting"]
        n = ex["images"]
        results["models"][l]["exact_count_ci_default_production_test"] = {"value": ex["exact_count_accuracy"], "wilson95": wilson(round(ex["exact_count_accuracy"] * n), n)}
    with open(os.path.join(OUT, "benchmark_results.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=float)
    with open(os.path.join(OUT, "benchmark_results.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flat[0]))
        w.writeheader()
        w.writerows(flat)
    print("wrote benchmark_results.json / .csv")
    stage_visuals(args, dumps)
    return 0


# ------------------------------------------------------------------------------------------------ visuals
def draw(im, gt, pred, conf, thr, title):
    tp, used, dup = pm.match(pred[conf >= thr], conf[conf >= thr], gt, 0.5)
    p = pred[conf >= thr]
    out = im.copy()
    lw = max(2, im.shape[0] // 400)
    for j, g in enumerate(gt):
        col = (0, 200, 0) if used[j] else (0, 0, 255)           # green = found, red = missed
        cv2.rectangle(out, (int(g[0]), int(g[1])), (int(g[2]), int(g[3])), col, lw)
    for k, b in enumerate(p):
        col = (255, 160, 0) if tp[k] else ((0, 255, 255) if dup[k] else (255, 0, 255))   # blue ok, yellow duplicate, magenta false positive
        cv2.rectangle(out, (int(b[0]) + 3, int(b[1]) + 3), (int(b[2]) - 3, int(b[3]) - 3), col, 1)
    cv2.rectangle(out, (0, 0), (out.shape[1], 54), (0, 0, 0), -1)
    cv2.putText(out, f"{title}  GT={len(gt)} pred={len(p)} TP={int(tp.sum())} FP={int((~tp & ~dup).sum())} dup={int(dup.sum())} missed={int((~used).sum())}",
                (10, 38), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
    return out


def stage_visuals(args, dumps) -> int:
    a, b = args.labels[0], args.labels[1]
    ra = {r["file"]: r for r in dumps[(a, "test")]["runs"]["raw/0.5"]}
    rb = {r["file"]: r for r in dumps[(b, "test")]["runs"]["raw/0.5"]}
    thr = PRODUCTION["conf"]
    stats = []
    for f in ra:
        s = []
        for r in (ra[f], rb[f]):
            pred, conf = np.array(r["pred"], float).reshape(-1, 4), np.array(r["conf"], float)
            gt = np.array(r["gt"], float).reshape(-1, 4)
            tp, used, dup = pm.match(pred[conf >= thr], conf[conf >= thr], gt, 0.5)
            ok = int(tp.sum())
            s.append((ok, int((~tp & ~dup).sum()), len(gt)))
        stats.append((f, s[0], s[1]))
    def f1(t):
        tp, fp, g = t
        return 2 * tp / max(2 * tp + fp + (g - tp), 1)
    ranked = sorted(stats, key=lambda x: f1(x[2]) - f1(x[1]))
    both_ok = sorted([x for x in stats if f1(x[1]) > .8 and f1(x[2]) > .8], key=lambda x: -x[1][2])
    both_fail = sorted([x for x in stats if f1(x[1]) < .5 and f1(x[2]) < .5 and x[1][2] > 0], key=lambda x: x[1][2])
    picks = {"original_better": ranked[:3], "pio_v1_better": ranked[::-1][:3], "both_succeed": both_ok[:2], "both_fail": both_fail[:3]}
    # an empty-label frame and a seeded random sample guard against cherry-picking
    empty = [x for x in stats if x[1][2] == 0][:2]
    rnd = random.Random(7).sample(stats, min(4, len(stats)))
    picks["empty_label_frames"], picks["seeded_random"] = empty, rnd
    vdir = os.path.join(OUT, "visual_errors")
    os.makedirs(vdir, exist_ok=True)
    with open(os.path.join(vdir, ".gitignore"), "w") as fh:
        fh.write("*.jpg\n*.png\n")
    index = {}
    for cat, items in picks.items():
        for f, *_ in items:
            im = cv2.imread(os.path.join(GEL, f), cv2.IMREAD_COLOR)
            panels = []
            for label, rr in ((a, ra), (b, rb)):
                r = rr[f]
                panels.append(draw(im, np.array(r["gt"], float).reshape(-1, 4), np.array(r["pred"], float).reshape(-1, 4), np.array(r["conf"], float), thr, label))
            sheet = np.hstack(panels)
            sheet = cv2.resize(sheet, (sheet.shape[1] * 2 // 3, sheet.shape[0] * 2 // 3), interpolation=cv2.INTER_AREA)
            name = f"{cat}__{os.path.basename(f)[:40]}.jpg"
            cv2.imwrite(os.path.join(vdir, name), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
            index.setdefault(cat, []).append({"image": name, "source": f, "original_model(tp,fp,gt)": next(s for s in stats if s[0] == f)[1], "pio_v1(tp,fp,gt)": next(s for s in stats if s[0] == f)[2]})
    with open(os.path.join(vdir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump({"legend": "left = " + a + ", right = " + b + "; green GT found, red GT missed, blue prediction ok, magenta false positive, yellow duplicate; raw mode conf>=0.5",
                   "pictures": index}, fh, indent=1)
    print("visuals ->", vdir)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="stage", required=True)
    m = sub.add_parser("manifest")
    m.add_argument("--seed", type=int, default=20261215)
    r = sub.add_parser("run")
    r.add_argument("--role", required=True, choices=["dev", "test"])
    r.add_argument("--detector", required=True, choices=["legacy", "candidate"])
    r.add_argument("--candidate-path", default="")
    r.add_argument("--label", required=True)
    r.add_argument("--limit", type=int, default=0)
    for name in ("freeze", "report"):
        p = sub.add_parser(name)
        p.add_argument("--labels", nargs="+", default=["original", "pio_v1"])
    args = ap.parse_args()
    return {"manifest": stage_manifest, "run": stage_run, "freeze": stage_freeze, "report": stage_report}[args.stage](args)


if __name__ == "__main__":
    raise SystemExit(main())
