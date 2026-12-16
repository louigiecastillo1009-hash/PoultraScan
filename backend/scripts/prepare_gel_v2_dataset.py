"""Build the EXPERIMENTAL GEL-assisted V2 training dataset (isolated output; GEL, PIO and every model are only read).

  python scripts/prepare_gel_v2_dataset.py --force            # -> datasets/prepared/poultryscan_gel_v2_experimental/
  python scripts/prepare_gel_v2_dataset.py --force --zip      # also writes datasets/prepared/poultryscan_gel_v2_prepared.zip

Sources
  PIO  (domain A)  taken from the V1 prepared dataset so every V1 split is preserved. Train: originals + CLEAN crops (no half-visible bird).
                   Val/test: originals + the V1 crops (kept so V1 numbers stay comparable). PIO test is never trained on or tuned on.
  GEL  (domain D)  pooled from all three Roboflow splits and RE-SPLIT by connected component (camera-day + near-duplicate + identical-bytes links),
                   because the supplied split leaks (docs/gel/GEL_AUDIT.md). The 270 images of the existing GEL benchmark manifest
                   (docs/gel/model_comparison/eval_manifest.csv) and EVERY image sharing a component with them are excluded from train/val;
                   the manifest images are copied unchanged into images/heldout_dev and images/heldout_test for evaluation only.
  hard negatives   GEL images whose label file is empty (source-curated, NOT verified by us) + optional human-verified folder (--hard-negatives).
  domains B/C      optional human-verified photographs via --sources (same registry format as prepare_mixed_v2_dataset.py). None exist today.

Rules: unverified_proposal annotations are refused; images with a malformed label row are dropped (never repaired); crops come only from
images with <= --crop-max-boxes labelled birds (dense GEL scenes are likely incompletely labelled) and never cut through a bird
(v2_common.strict_crop_plan); there is NO cap of six birds anywhere - full crowded scenes are kept (train, val and held-out).
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import os
import random
import re
import shutil
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import evaluate_gel_models as egm  # noqa: E402  (read-only reuse: DSU, dhash256, bucket_of, NEAR_DUP_HAMMING)
import pio_common as pc  # noqa: E402
import prepare_mixed_v2_dataset as pmv  # noqa: E402
import v2_common as v2  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GEL = os.path.join(BACKEND, "datasets", "GEL")
EVAL_MANIFEST = os.path.join(BACKEND, "docs", "gel", "model_comparison", "eval_manifest.csv")
DEFAULT_OUT = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental")
GEL_LICENSE = "CC BY 4.0 (Roboflow Universe gel/broiler-chicken-hh3fw v8; attribution: HAFL, Switzerland) - self-declared, unverified"
PIO_LICENSE = "CC BY 4.0 (Zenodo 10.5281/zenodo.16686320)"
# GEL originals taken per count bucket (train / val). 1-6 is taken whole (the product range); crowded buckets are capped.
ORIG_QUOTA = {"train": {"1": 10 ** 6, "2": 10 ** 6, "3": 10 ** 6, "4": 10 ** 6, "5": 10 ** 6, "6": 10 ** 6, "7-15": 120, "16-40": 140, "41-100": 100, ">100": 60},
              "val": {"1": 10 ** 6, "2": 10 ** 6, "3": 10 ** 6, "4": 10 ** 6, "5": 10 ** 6, "6": 10 ** 6, "7-15": 25, "16-40": 25, "41-100": 20, ">100": 12}}
PIPELINE_VERSION = "gel_v2_prep_1"


def sha256_file(path):
    return v2.sha256_file(path)


# ------------------------------------------------------------------------------------------------ GEL index + grouping
def index_gel() -> list[dict]:
    rows = []
    for split in egm.SPLITS:
        idir, ldir = os.path.join(GEL, split, "images"), os.path.join(GEL, split, "labels")
        for name in pc.list_images(idir):
            stem = os.path.splitext(name)[0]
            lp = os.path.join(ldir, stem + ".txt")
            rep = pc.read_label_file(lp)
            mm = re.match(r"^rpi_(\d{8})_(\d{4})_cam_(\d+)_", name, re.I)
            rows.append({"orig_split": split, "name": name, "rel": f"{split}/images/{name}", "path": os.path.join(idir, name), "label_path": lp,
                         "camera_day": f"cam{mm.group(3)}_{mm.group(1)}" if mm else f"unparsed_{stem[:24]}",
                         "boxes_norm": rep.rows, "label_problems": len(rep.problems) + rep.duplicates, "label_problem_detail": list(rep.problems)[:3]})
    return rows


def group_gel(rows: list[dict]) -> dict:
    """Attach sha256 / dhash256 / component. Conservative: ALL pairs are compared (the benchmark manifest used a hash-prefix bucket)."""
    dsu = egm.DSU()
    for r in rows:
        img = cv2.imread(r["path"], cv2.IMREAD_COLOR)
        r["w"], r["h"] = img.shape[1], img.shape[0]
        r["sha256"], r["hash"] = sha256_file(r["path"]), egm.dhash256(img)
        r["count"] = len(r["boxes_norm"])
        dsu.find(r["rel"])
    by_cd, by_sha = {}, {}
    for r in rows:
        dsu.union(by_cd.setdefault(r["camera_day"], r["rel"]), r["rel"])
        dsu.union(by_sha.setdefault(r["sha256"], r["rel"]), r["rel"])
    pairs = 0
    for i, a in enumerate(rows):
        ha = a["hash"]
        for b in rows[i + 1:]:
            if bin(ha ^ b["hash"]).count("1") <= egm.NEAR_DUP_HAMMING:
                dsu.union(a["rel"], b["rel"])
                pairs += 1
    for r in rows:
        r["component"] = dsu.find(r["rel"])
    return {"near_duplicate_pairs": pairs, "components": len({r["component"] for r in rows})}


# ------------------------------------------------------------------------------------------------ writers
def to_xyxy(rep_rows, w, h):
    return [((xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h) for _, xc, yc, bw, bh in rep_rows]


def add_row(rows_out, out, rel, split, domain, kind, source_dataset, source_id, ann, group, boxes, verification, transform, license_, w, h, source_sha=""):
    rows_out.append({"file": rel, "split": split, "domain": domain, "kind": kind, "source_dataset": source_dataset, "source_id": source_id,
                     "annotation_id": ann, "group": group, "boxes": boxes, "verification": verification, "transform": transform,
                     "sha256": sha256_file(os.path.join(out, rel)), "license": license_, "width": w, "height": h})


def copy_gel_original(r, out, split, rows_out, kind="original", verification="source_curated"):
    name = f"D_{r['camera_day']}_{r['sha256'][:10]}"
    rel = f"images/{split}/{name}.jpg"
    dst = os.path.join(out, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(r["path"], dst)                      # byte-identical copy: checksum is the source checksum
    lines = v2.xyxy_to_yolo_lines(to_xyxy(r["boxes_norm"], r["w"], r["h"]), r["w"], r["h"])
    pmv.write_labels(os.path.join(out, "labels", split, name + ".txt"), lines)
    add_row(rows_out, out, rel, split, "D", kind, "GEL", r["rel"], os.path.basename(r["label_path"]), f"GEL:{r['component']}", len(lines),
            verification, "copied_byte_identical", GEL_LICENSE, r["w"], r["h"])
    return len(lines)


# ------------------------------------------------------------------------------------------------ main assembly
def select_gel(pool, split, rng, cap_per_cd, stats):
    quota = dict(ORIG_QUOTA[split])
    used = collections.Counter()
    chosen = []
    order = [r for r in pool if r["label_problems"] == 0]
    rng.shuffle(order)
    # empty images are hard negatives: counted separately below
    for r in order:
        b = egm.bucket_of(r["count"])
        if b == "0" or quota.get(b, 0) <= 0 or used[r["camera_day"]] >= cap_per_cd:
            continue
        quota[b] -= 1
        used[r["camera_day"]] += 1
        chosen.append(r)
    stats[f"gel_{split}_originals_by_bucket"] = dict(collections.Counter(egm.bucket_of(r["count"]) for r in chosen))
    return chosen


def gel_crops(pool, split, out, rows_out, rng, per_count, max_boxes, stats):
    quota = {n: per_count for n in range(1, 7)}
    cand = [r for r in pool if r["label_problems"] == 0 and 1 <= r["count"] <= max_boxes]
    rng.shuffle(cand)
    made = collections.Counter()
    for r in cand:
        if all(v <= 0 for v in quota.values()):
            break
        boxes = to_xyxy(r["boxes_norm"], r["w"], r["h"])
        img = None
        for c in v2.propose_clean_crops(boxes, r["w"], r["h"], rng, quota):
            img = img if img is not None else cv2.imread(r["path"], cv2.IMREAD_COLOR)
            x1, y1, x2, y2 = c["win"]
            name = f"D_{r['camera_day']}_{r['sha256'][:10]}__k{len(rows_out):06d}n{c['count']}"
            rel = f"images/{split}/{name}.jpg"
            os.makedirs(os.path.join(out, "images", split), exist_ok=True)
            cv2.imwrite(os.path.join(out, rel), img[y1:y2, x1:x2], [cv2.IMWRITE_JPEG_QUALITY, 92])
            lines = v2.xyxy_to_yolo_lines(c["boxes"], x2 - x1, y2 - y1)
            pmv.write_labels(os.path.join(out, "labels", split, name + ".txt"), lines)
            add_row(rows_out, out, rel, split, "D", "crop_clean", "GEL", r["rel"], os.path.basename(r["label_path"]), f"GEL:{r['component']}", len(lines),
                    "source_curated", f"crop_window_{x1}_{y1}_{x2}_{y2};policy=strict_clean_v2", GEL_LICENSE, x2 - x1, y2 - y1)
            made[c["count"]] += 1
    stats[f"gel_{split}_crops_by_count"] = dict(sorted(made.items()))


def hard_negatives(folder, out, rows_out, stats):
    """Optional human-verified negative photographs: <folder>/manifest.csv with columns file,category,reviewer,verified_no_chickens (yes)."""
    if not folder:
        stats["hard_negatives_external"] = 0
        return
    mf = os.path.join(folder, "manifest.csv")
    n = 0
    with open(mf, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if (r.get("verified_no_chickens") or "").strip().lower() != "yes" or not (r.get("reviewer") or "").strip():
                continue
            src = os.path.join(folder, r["file"])
            im = cv2.imread(src, cv2.IMREAD_COLOR)
            if im is None:
                continue
            digest = sha256_file(src)
            split = "val" if int(digest[:8], 16) % 100 < 15 else "train"          # by photo hash: a photo never straddles splits
            name = f"N_{r.get('category', 'neg')}_{digest[:10]}"
            rel = f"images/{split}/{name}.jpg"
            os.makedirs(os.path.join(out, "images", split), exist_ok=True)
            _, w, h = pmv.save_image(im, os.path.join(out, rel), 1280)
            pmv.write_labels(os.path.join(out, "labels", split, name + ".txt"), [])
            add_row(rows_out, out, rel, split, "N", "hard_negative", "own_hard_negatives", r["file"], "", f"N:{digest[:10]}", 0, "human_verified",
                    f"reviewer={r['reviewer']};category={r.get('category', '')}", "owner-provided, private", w, h)
            n += 1
    stats["hard_negatives_external"] = n


def contact_sheet(out, rows, title, path, n=24, seed=1, cols=6, cell=300):
    rng = random.Random(seed)
    sel = rng.sample(rows, min(n, len(rows)))
    tiles = []
    for r in sel:
        im = cv2.imread(os.path.join(out, r["file"]), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        lab = os.path.join(out, "labels", r["split"] if not r["split"].startswith("heldout") else r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
        for ln in open(lab, encoding="utf-8").read().splitlines():
            p = ln.split()
            if len(p) == 5:
                xc, yc, bw, bh = (float(v) for v in p[1:])
                cv2.rectangle(im, (int((xc - bw / 2) * w), int((yc - bh / 2) * h)), (int((xc + bw / 2) * w), int((yc + bh / 2) * h)), (0, 255, 0), max(1, w // 400))
        s = cell / max(h, w)
        t = cv2.resize(im, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
        canvas = np.full((cell, cell, 3), 30, np.uint8)
        canvas[: t.shape[0], : t.shape[1]] = t
        cv2.putText(canvas, f"{r['boxes']} birds", (4, cell - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(canvas)
    while len(tiles) % cols:
        tiles.append(np.full((cell, cell, 3), 30, np.uint8))
    sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    cv2.putText(sheet, title, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.imwrite(path, sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])


def quality_checks(out, rows, heldout_components, gel_by_rel):
    problems, label_rows, dup_rows, empty = [], 0, 0, 0
    for r in rows:
        ip = os.path.join(out, r["file"])
        lp = os.path.join(out, "labels", r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
        im = cv2.imread(ip, cv2.IMREAD_COLOR)
        if im is None:
            problems.append(f"undecodable image {r['file']}")
            continue
        if im.shape[1] != int(r["width"]) or im.shape[0] != int(r["height"]):
            problems.append(f"size mismatch {r['file']}")
        if not os.path.exists(lp):
            problems.append(f"missing label {lp}")
            continue
        seen = set()
        n = 0
        for ln in open(lp, encoding="utf-8").read().splitlines():
            if not ln.strip():
                continue
            p = ln.split()
            n += 1
            try:
                cls, xc, yc, bw, bh = int(p[0]), *(float(v) for v in p[1:5])
                assert len(p) == 5 and cls == 0 and bw > 0 and bh > 0
                assert -1e-6 <= xc - bw / 2 and xc + bw / 2 <= 1 + 1e-6 and -1e-6 <= yc - bh / 2 and yc + bh / 2 <= 1 + 1e-6
            except Exception:  # noqa: BLE001
                problems.append(f"invalid label row {lp}: {ln[:40]}")
                continue
            if ln in seen:
                dup_rows += 1
            seen.add(ln)
        label_rows += n
        empty += n == 0
        if n != int(r["boxes"]):
            problems.append(f"{r['file']}: manifest boxes {r['boxes']} != label rows {n}")
        if r["verification"] not in v2.TRAINABLE_VERIFICATIONS and not r["split"].startswith("heldout"):
            problems.append(f"{r['file']}: verification {r['verification']}")
    if dup_rows:
        problems.append(f"{dup_rows} exact duplicate label rows")
    # leakage: group -> splits ; held-out components must never appear in train/val ; identical bytes must not cross splits
    g_split = collections.defaultdict(set)
    for r in rows:
        g_split[r["group"]].add(r["split"])
    # dev/test overlap INSIDE the held-out benchmark is reported, not a training-leakage problem (dev only freezes thresholds)
    heldout_overlap = [g for g, s in g_split.items() if s == {"heldout_dev", "heldout_test"}]
    problems += [f"group {g} spans {sorted(s)}" for g, s in g_split.items() if len(s) > 1 and g not in heldout_overlap]
    bad = [r["file"] for r in rows if r["domain"] == "D" and r["split"] in ("train", "val") and r["group"].split(":", 1)[1] in heldout_components]
    problems += [f"held-out component leaked into {f}" for f in bad]
    shas = collections.defaultdict(set)
    for r in rows:
        if r["kind"] in ("original", "photo", "hard_negative", "heldout"):
            shas[r["sha256"]].add(r["split"])
    problems += [f"identical bytes in {sorted(s)}" for s in shas.values() if len(s) > 1]
    return {"problem_count": len(problems), "problems": problems[:50], "label_rows": label_rows, "images_with_zero_boxes": empty,
            "heldout_components_excluded": len(heldout_components),
            "benchmark_dev_test_shared_components_under_strict_grouping": heldout_overlap}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--v1", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--sources", default="", help="optional registry of human-verified domain B/C photographs (prepare_mixed_v2_dataset format)")
    ap.add_argument("--hard-negatives", default="", help="optional folder with manifest.csv of human-verified chicken-free photographs")
    ap.add_argument("--val-fraction", type=float, default=0.15)
    ap.add_argument("--pio-crops-per-count", type=int, default=100)
    ap.add_argument("--gel-crops-per-count", type=int, default=70)
    ap.add_argument("--gel-val-crops-per-count", type=int, default=12)
    ap.add_argument("--crop-max-boxes", type=int, default=60)
    ap.add_argument("--gel-empty-train", type=int, default=40)
    ap.add_argument("--gel-empty-val", type=int, default=8)
    ap.add_argument("--cap-per-camera-day-train", type=int, default=6)
    ap.add_argument("--cap-per-camera-day-val", type=int, default=3)
    ap.add_argument("--original-max-side", type=int, default=1280)
    ap.add_argument("--hash-distance", type=int, default=6)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--zip", action="store_true")
    args = ap.parse_args()

    out, v1 = os.path.abspath(args.out), os.path.abspath(args.v1)
    if os.path.commonpath([out, v1]) in (out, v1) or os.path.commonpath([out, GEL]) in (out, GEL):
        raise SystemExit("Refusing: output must be separate from the V1 and GEL folders.")
    if os.path.exists(out):
        if not (args.force and os.path.exists(os.path.join(out, "preparation_report.json"))):
            raise SystemExit(f"{out} exists. Use --force to rebuild a folder this tool created.")
        shutil.rmtree(out)
    os.makedirs(out)
    t0, rng = time.time(), random.Random(args.seed)
    report = {"tool": "scripts/prepare_gel_v2_dataset.py", "pipeline": PIPELINE_VERSION, "seed": args.seed, "args": {k: v for k, v in vars(args).items()}}
    rows, stats = [], {}

    # ---- GEL: index, group, exclude the existing benchmark's groups
    print("indexing + hashing GEL ...", flush=True)
    gel = index_gel()
    report["gel_grouping"] = group_gel(gel)
    gel_by_rel = {r["rel"]: r for r in gel}
    bench = list(csv.DictReader(open(EVAL_MANIFEST, encoding="utf-8")))
    missing = [b["file"] for b in bench if b["file"] not in gel_by_rel]
    if missing:
        raise SystemExit(f"benchmark manifest references files not found in GEL: {missing[:3]}")
    for b in bench:
        if gel_by_rel[b["file"]]["sha256"] != b["sha256"]:
            raise SystemExit(f"benchmark checksum mismatch for {b['file']}: GEL folder changed since the benchmark was built")
    held_components = {gel_by_rel[b["file"]]["component"] for b in bench}
    held_camera_days = {gel_by_rel[b["file"]]["camera_day"] for b in bench}
    excluded_rel = [r for r in gel if r["component"] in held_components]
    pool = [r for r in gel if r["component"] not in held_components]
    dropped_labels = [r for r in pool if r["label_problems"]]
    report["gel_exclusion"] = {"benchmark_images": len(bench), "benchmark_components": len(held_components), "benchmark_camera_days": len(held_camera_days),
                               "images_excluded_from_training_due_to_shared_component": len(excluded_rel), "images_remaining": len(pool),
                               "images_dropped_for_label_problems": [{"file": r["rel"], "detail": r["label_problem_detail"]} for r in dropped_labels][:20],
                               "all_gel_images_with_label_problems": sum(1 for r in gel if r["label_problems"])}
    comps = collections.defaultdict(list)
    for r in pool:
        comps[r["component"]].append(r["rel"])
    comp_split = v2.assign_groups_to_splits(dict(comps), {"train": 1 - args.val_fraction, "val": args.val_fraction}, args.seed)
    for r in pool:
        r["split"] = comp_split[r["component"]]
    report["gel_pool_split_images"] = dict(collections.Counter(r["split"] for r in pool))

    # ---- GEL examples
    for split, cap, ncrop, nempty in (("train", args.cap_per_camera_day_train, args.gel_crops_per_count, args.gel_empty_train),
                                      ("val", args.cap_per_camera_day_val, args.gel_val_crops_per_count, args.gel_empty_val)):
        sp_pool = [r for r in pool if r["split"] == split]
        for r in select_gel(sp_pool, split, rng, cap, stats):
            copy_gel_original(r, out, split, rows)
        empties = [r for r in sp_pool if r["count"] == 0 and r["label_problems"] == 0]
        rng.shuffle(empties)
        used = collections.Counter()
        taken = 0
        for r in empties:
            if taken >= nempty or used[r["camera_day"]] >= cap:
                continue
            copy_gel_original(r, out, split, rows, kind="negative_empty")
            used[r["camera_day"]] += 1
            taken += 1
        stats[f"gel_{split}_empty_negatives"] = taken
        stats[f"gel_{split}_empty_available"] = len(empties)
        gel_crops(sp_pool, split, out, rows, rng, ncrop, args.crop_max_boxes, stats)
    # held-out GEL images (evaluation only)
    for b in bench:
        r = gel_by_rel[b["file"]]
        split = "heldout_" + b["role"]
        copy_gel_original(r, out, split, rows, kind="heldout", verification="source_curated")

    # ---- PIO (domain A) through the existing V1-preserving collector
    pio_args = argparse.Namespace(crops_per_count=args.pio_crops_per_count, val_crops_per_count=0, test_crops_per_count=0,
                                  original_max_side=args.original_max_side)
    print("collecting PIO ...", flush=True)
    stats["pio"] = pmv.collect_domain_a(v1, out, pio_args, rng, rows, {})

    # ---- optional human-verified sources
    excluded_dups = []
    stats["external_sources"] = {}
    if args.sources:
        ns = argparse.Namespace(seed=args.seed, hash_distance=args.hash_distance, val_fraction=args.val_fraction, test_fraction=0.0, original_max_side=args.original_max_side)
        for src in json.load(open(args.sources, encoding="utf-8"))["sources"]:
            stats["external_sources"][src["name"]] = pmv.collect_external(src, out, ns, rows, {}, excluded_dups)
    hard_negatives(args.hard_negatives, out, rows, stats)

    # ---- lists + data.yaml
    by = collections.defaultdict(list)
    for r in rows:
        by[r["split"]].append(r)
    train_kinds = ("original", "crop_clean", "photo", "negative_empty", "hard_negative")
    lists = {"train": [r for r in by["train"] if r["kind"] in train_kinds],
             "val_selection": [r for r in by["val"] if r["kind"] in train_kinds + ("crop_v1",)],
             "test_pio": [r for r in by["test"] if r["domain"] == "A"],
             "dev_gel_heldout": by["heldout_dev"], "test_gel_heldout": by["heldout_test"]}
    for name, items in lists.items():
        with open(os.path.join(out, name + ".txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join("./" + r["file"] for r in items) + "\n")
    with open(os.path.join(out, "data.yaml"), "w", encoding="utf-8") as fh:
        fh.write("# Generated by scripts/prepare_gel_v2_dataset.py (no absolute path: the Kaggle notebook injects `path`).\n"
                 "train: train.txt\nval: val_selection.txt\nnames:\n  0: chicken\n")

    # ---- manifest, checks, contact sheets
    with open(os.path.join(out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=v2.V2_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    qc = quality_checks(out, rows, held_components, gel_by_rel)
    sheets = os.path.join(out, "contact_sheets")
    os.makedirs(sheets, exist_ok=True)
    pick = lambda cond: [r for r in rows if cond(r)]  # noqa: E731
    contact_sheet(out, pick(lambda r: r["split"] == "train" and r["domain"] == "D" and r["kind"] == "original"), "GEL train originals", os.path.join(sheets, "gel_train_originals.jpg"))
    contact_sheet(out, pick(lambda r: r["split"] == "train" and r["domain"] == "D" and r["kind"] == "crop_clean"), "GEL train clean crops", os.path.join(sheets, "gel_train_crops.jpg"))
    contact_sheet(out, pick(lambda r: r["kind"] == "negative_empty"), "GEL empty-label negatives (source-curated, UNVERIFIED by us)", os.path.join(sheets, "gel_empty_negatives.jpg"), n=30)
    contact_sheet(out, pick(lambda r: r["split"] == "train" and r["domain"] == "A" and r["kind"] == "crop_clean"), "PIO train clean crops", os.path.join(sheets, "pio_train_crops.jpg"))
    contact_sheet(out, pick(lambda r: r["split"] == "train" and r["domain"] == "A" and r["kind"] == "original"), "PIO train originals", os.path.join(sheets, "pio_train_originals.jpg"))

    def bucket(n):
        return "0" if n == 0 else str(n) if n <= 6 else ">6"
    dist = collections.defaultdict(collections.Counter)
    for r in rows:
        dist[f"{r['split']}/{r['domain']}"][bucket(int(r["boxes"]))] += 1
    train_dom = collections.Counter(r["domain"] for r in lists["train"])
    report.update({"stats": stats, "quality": qc, "unique_images_by_split_domain_kind": {f"{s}/{d}/{k}": n for (s, d, k), n in sorted(collections.Counter((r["split"], r["domain"], r["kind"]) for r in rows).items())},
                   "group_size_distribution": {k: dict(sorted(v.items())) for k, v in sorted(dist.items())},
                   "train_images": len(lists["train"]), "train_source_proportions": {d: round(n / max(1, len(lists["train"])), 3) for d, n in sorted(train_dom.items())},
                   "val_images": len(lists["val_selection"]),
                   "limitations": ["No human-verified side-view / smartphone / hard-negative equipment photographs exist locally: the dataset is overhead/fixed-camera only.",
                                   "GEL empty-label images are source-curated negatives that were not verified by us; GEL dense scenes are known to miss some birds.",
                                   "GEL grouping is by camera-day + near-duplicate + identical bytes (conservative); true acquisition groups beyond that cannot be known.",
                                   "PIO val/test crops use the V1 visibility policy (some half-visible birds), kept for comparability with V1."],
                   "seconds": round(time.time() - t0)})
    v2.write_json(os.path.join(out, "preparation_report.json"), report)
    v2.write_json(os.path.join(out, "source_metadata.json"), {
        "GEL": {"name": "Roboflow Universe gel/broiler-chicken-hh3fw v8", "license": GEL_LICENSE, "images_used": sum(1 for r in rows if r["domain"] == "D"),
                "attribution": "University of Agricultural, Forest and Food Sciences HAFL, Switzerland (via Roboflow Universe)"},
        "PIO": {"name": "Poultry-in-Overhead Zenodo 10.5281/zenodo.16686320", "license": PIO_LICENSE, "images_used": sum(1 for r in rows if r["domain"] == "A")},
        "models": "Ultralytics YOLOv8 code and weights are AGPL-3.0 (or Ultralytics enterprise licence). Decide before distributing weights.",
        "excluded_from_package": ["API keys", ".env files", "raw unused datasets", "private/unauthorised photographs", "training artifacts"]})
    with open(os.path.join(out, "LICENSES.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"GEL: {GEL_LICENSE}\nPIO: {PIO_LICENSE}\nUltralytics YOLOv8: AGPL-3.0 unless an enterprise licence is obtained.\n")
    rule_src = os.path.join(BACKEND, "training", "gel_v2", "selection_rule.yaml")
    if os.path.exists(rule_src):                      # the notebook's pilot check reads the frozen rule from the dataset root
        shutil.copyfile(rule_src, os.path.join(out, "selection_rule.yaml"))
        report["selection_rule_sha256"] = sha256_file(rule_src)
        v2.write_json(os.path.join(out, "preparation_report.json"), report)
    print(json.dumps({k: report[k] for k in ("gel_exclusion", "train_images", "val_images", "train_source_proportions", "quality")}, indent=1, default=str))

    if args.zip:
        zp = os.path.join(os.path.dirname(out), "poultryscan_gel_v2_prepared.zip")
        if os.path.exists(zp):
            os.remove(zp)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_STORED) as z:
            for base, _, files in os.walk(out):
                for f in files:
                    full = os.path.join(base, f)
                    z.write(full, os.path.join("poultryscan_gel_v2_experimental", os.path.relpath(full, out)))
        print("zip:", zp, round(os.path.getsize(zp) / 1048576, 1), "MB", "sha256", sha256_file(zp))
    return 1 if qc["problem_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
