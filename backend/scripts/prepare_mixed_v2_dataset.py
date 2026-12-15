"""Build the mixed-domain V2 training dataset WITHOUT touching the V1 dataset, PIO, or any source folder.

  python scripts/prepare_mixed_v2_dataset.py --sources datasets/external/sources_v2.json --benchmark datasets/smartphone_benchmark \
      --out datasets/prepared/poultryscan_mixed_v2

Domains: A = PIO (taken from the V1 prepared dataset so the V1 splits are preserved exactly), B = side/angled public photographs,
C = verified PoultryScan application photographs (both registered in the --sources file). The independent smartphone benchmark (--benchmark)
is NEVER included; any candidate image that is a near-duplicate of a benchmark photograph is excluded and listed in the report.

Key rules
  * Splits are by near-duplicate COMPONENT, never by image. PIO keeps its V1 split of every source photograph.
  * Only human_verified / source_curated boxes are used. unverified_proposal annotations are refused.
  * Domain-A crops for training are 'clean' crops (no half-visible chickens, see v2_common.strict_crop_plan). The V1 crops are kept for val/test
    ONLY, as kind `crop_v1`, so V1 results stay comparable.
  * Within-train oversampling (mixture) is expressed as repeated lines in train.txt; unique photograph counts are reported separately.
  * Every image gets a manifest row with source, ids, group, domain, verification, transformation history and sha256.
"""
import argparse
import collections
import csv
import json
import os
import random
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402

import pio_common as pc  # noqa: E402
import v2_common as v2  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# D = overhead / fixed-camera research imagery (e.g. GEL): SUPPLEMENTARY, deliberately a small share. A,B,C unchanged in meaning.
DEFAULT_MIX = {"B": 0.5, "A": 0.25, "C": 0.1, "D": 0.15}
# Training is blocked (reported, not enforced here) until enough side/angled (B) or app (C) photographs exist. HYPOTHESIS thresholds.
MIN_SIDE_VIEW_TRAIN, MIN_SIDE_VIEW_VAL = 300, 50


def parse_mix(text: str) -> dict:
    mix = {}
    for part in text.split(","):
        k, v = part.split("=")
        mix[k.strip().upper()] = float(v)
    if abs(sum(mix.values()) - 1.0) > 1e-6:
        raise SystemExit("--mix fractions must sum to 1")
    return mix


def save_image(src_bgr, dst, max_side: int | None):
    h, w = src_bgr.shape[:2]
    transform = []
    if max_side and max(h, w) > max_side:
        s = max_side / max(h, w)
        src_bgr = cv2.resize(src_bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
        transform.append(f"resized_long_side_{max_side}")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    cv2.imwrite(dst, src_bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return transform, src_bgr.shape[1], src_bgr.shape[0]


def write_labels(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + ("\n" if lines else ""))


# ------------------------------------------------------------------------------------------- domain A (PIO, via V1)
def collect_domain_a(v1: str, out: str, args, rng, rows_out: list, forbidden: dict):
    with open(os.path.join(v1, "manifest.csv"), encoding="utf-8") as fh:
        v1_rows = list(csv.DictReader(fh))
    originals = [r for r in v1_rows if r["kind"] == "original"]
    quotas = {"train": args.crops_per_count, "val": args.val_crops_per_count, "test": args.test_crops_per_count}
    clean_quota = {sp: {n: quotas[sp] for n in range(1, 7)} for sp in v2.SPLITS}
    order = list(originals)
    rng.shuffle(order)
    stats = collections.Counter()
    for r in order:
        split = r["split"]
        stem = os.path.splitext(os.path.basename(r["file"]))[0]
        img = cv2.imread(os.path.join(v1, r["file"]), cv2.IMREAD_COLOR)
        h, w = img.shape[:2]
        rep = pc.read_label_file(os.path.join(v1, "labels", split, stem + ".txt"))
        boxes = [((xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h) for _, xc, yc, bw, bh in rep.rows]
        # original photograph (re-encoded at a smaller size: Ultralytics resizes to 640 anyway; labels are normalised so they are unchanged)
        name = f"A_{stem}"
        dst = os.path.join(out, "images", split, name + ".jpg")
        transform, ow, oh = save_image(img, dst, args.original_max_side)
        lines = v2.xyxy_to_yolo_lines(boxes, w, h)
        stats["subpixel_boxes_dropped"] += len(boxes) - len(lines)           # recorded, never silent
        write_labels(os.path.join(out, "labels", split, name + ".txt"), lines)
        rows_out.append({"file": f"images/{split}/{name}.jpg", "split": split, "domain": "A", "kind": "original", "source_dataset": "PIO",
                         "source_id": stem, "annotation_id": stem + ".txt", "group": f"PIO:{r['component']}", "boxes": len(lines),
                         "verification": "source_curated", "transform": ";".join(["copied_from_v1_prepared"] + transform), "sha256": v2.sha256_file(dst),
                         "license": "CC BY 4.0 (Zenodo 10.5281/zenodo.16686320)", "width": ow, "height": oh})
        stats["originals_" + split] += 1
        # clean crops from the same photograph, same split
        for c in v2.propose_clean_crops(boxes, w, h, rng, clean_quota[split]):
            x1, y1, x2, y2 = c["win"]
            cname = f"A_{stem}__k{len(rows_out):06d}n{c['count']}"
            cdst = os.path.join(out, "images", split, cname + ".jpg")
            cv2.imwrite(cdst, img[y1:y2, x1:x2], [cv2.IMWRITE_JPEG_QUALITY, 92])
            clines = v2.xyxy_to_yolo_lines(c["boxes"], x2 - x1, y2 - y1)
            write_labels(os.path.join(out, "labels", split, cname + ".txt"), clines)
            rows_out.append({"file": f"images/{split}/{cname}.jpg", "split": split, "domain": "A", "kind": "crop_clean", "source_dataset": "PIO",
                             "source_id": stem, "annotation_id": stem + ".txt", "group": f"PIO:{r['component']}", "boxes": len(clines),
                             "verification": "source_curated", "transform": f"crop_window_{x1}_{y1}_{x2}_{y2};policy=strict_clean_v2", "sha256": v2.sha256_file(cdst),
                             "license": "CC BY 4.0 (Zenodo 10.5281/zenodo.16686320)", "width": x2 - x1, "height": y2 - y1})
            stats[f"crop_clean_{split}"] += 1
    # V1 crops: kept for val/test so V1 results remain comparable; never trained on
    for r in v1_rows:
        if r["kind"] != "crop" or r["split"] == "train":
            continue
        split, stem = r["split"], os.path.splitext(os.path.basename(r["file"]))[0]
        dst = os.path.join(out, "images", split, f"A1_{stem}.jpg")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(v1, r["file"]), dst)
        lab = open(os.path.join(v1, "labels", split, stem + ".txt"), encoding="utf-8").read()
        write_labels(os.path.join(out, "labels", split, f"A1_{stem}.txt"), lab.splitlines())
        im = cv2.imread(dst)
        rows_out.append({"file": f"images/{split}/A1_{stem}.jpg", "split": split, "domain": "A", "kind": "crop_v1", "source_dataset": "PIO",
                         "source_id": r["source"], "annotation_id": stem + ".txt", "group": f"PIO:{r['component']}", "boxes": r["boxes"],
                         "verification": "source_curated", "transform": "copied_from_v1_prepared;policy=v1_visibility_70_15", "sha256": v2.sha256_file(dst),
                         "license": "CC BY 4.0 (Zenodo 10.5281/zenodo.16686320)", "width": im.shape[1], "height": im.shape[0]})
        stats[f"crop_v1_{split}"] += 1
    return dict(stats)


# ------------------------------------------------------------------------------------------- domains B / C (registered external sources)
def read_external_boxes(src: dict, root: str):
    """Yield (rel_image_path, abs_image_path, boxes_xyxy, annotation_id)."""
    fmt = src["format"].lower()
    img_dir = os.path.join(root, src.get("images_dir", "images"))
    cats = src.get("categories")
    if fmt == "yolo":
        keep = set(src.get("class_ids", [0]))
        # `pool_splits` (e.g. ["train","valid","test"]) pools a Roboflow-style export so it can be RE-SPLIT by group
        # instead of trusting the supplied, leaky split.
        layouts = ([(os.path.join(root, sp, "images"), os.path.join(root, sp, "labels")) for sp in src["pool_splits"]]
                   if src.get("pool_splits") else [(img_dir, os.path.join(root, src.get("annotations", "labels")))])
        for idir, lab_dir in layouts:
            for name in pc.list_images(idir):
                p = os.path.join(idir, name)
                stem = os.path.splitext(name)[0]
                lf = os.path.join(lab_dir, stem + ".txt")
                im = cv2.imread(p)
                if im is None:
                    continue
                h, w = im.shape[:2]
                text = open(lf, encoding="utf-8").read() if os.path.exists(lf) else ""
                try:
                    boxes = v2.yolo_text_to_xyxy(text, w, h, keep)
                except ValueError:
                    continue            # a malformed label file is dropped, never repaired
                yield os.path.relpath(p, root), p, boxes, stem + ".txt"
    elif fmt == "coco":
        coco = json.load(open(os.path.join(root, src["annotations"]), encoding="utf-8"))
        per = v2.coco_to_boxes(coco, cats)
        for fname, rec in per.items():
            p = os.path.join(img_dir, fname)
            if os.path.exists(p):
                yield os.path.relpath(p, root), p, rec["boxes"], fname
    elif fmt == "voc":
        ann_dir = os.path.join(root, src.get("annotations", "annotations"))
        for name in pc.list_images(img_dir):
            p = os.path.join(img_dir, name)
            stem = os.path.splitext(name)[0]
            xf = os.path.join(ann_dir, stem + ".xml")
            if os.path.exists(xf):
                _, boxes = v2.voc_xml_to_xyxy(open(xf, encoding="utf-8").read(), cats)
                yield os.path.relpath(p, root), p, boxes, stem + ".xml"
    else:
        raise SystemExit(f"unsupported annotation format: {src['format']}")


def collect_external(src: dict, out: str, args, rows_out: list, forbidden: dict, excluded: list):
    name, domain, verification = src["name"], src["domain"].upper(), src.get("verification", "source_curated")
    if domain not in ("B", "C", "D"):
        raise SystemExit(f"{name}: domain must be B, C or D")
    if verification not in v2.TRAINABLE_VERIFICATIONS:
        raise SystemExit(f"{name}: verification '{verification}' is not allowed for training (unverified proposals are never trained on)")
    root = src["root"] if os.path.isabs(src["root"]) else os.path.join(BACKEND, src["root"])
    items, hashes, shas = {}, {}, {}
    candidates = [c for c in read_external_boxes(src, root) if c[2] or src.get("include_negatives", False)]
    cap = int(src.get("max_images") or 0)
    if cap and len(candidates) > cap:                     # deterministic subsample keeps a supplementary domain small
        candidates = sorted(random.Random(args.seed).sample(candidates, cap), key=lambda c: c[0])
    for rel, path, boxes, ann_id in candidates:
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None:
            continue
        key = rel
        items[key] = {"path": path, "boxes": boxes, "ann": ann_id, "size": im.shape[:2][::-1]}
        hashes[key] = pc.dhash(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
        shas[key] = v2.sha256_file(path)
    if forbidden:
        bad = {c for c, _, _ in v2.forbidden_overlap(hashes, forbidden, args.hash_distance)}
        for b in sorted(bad):
            excluded.append({"source": name, "image": b, "reason": "near-duplicate of an independent benchmark photograph"})
            items.pop(b), hashes.pop(b), shas.pop(b)
    comps = v2.near_duplicate_components(hashes, args.hash_distance, shas)
    if src.get("group_regex"):
        # acquisition-group leakage control: images sharing a camera/day (joined regex groups) are one unit, on top of near duplicates
        pat, by_key = re.compile(src["group_regex"]), {}
        uf = v2.UnionFind(sorted(comps))
        comp_id = {k: c for c, ks in comps.items() for k in ks}
        for k in items:
            m = pat.search(os.path.basename(k))
            if m:
                key = "-".join(g for g in m.groups() if g) if m.groups() else m.group(0)
                if key in by_key:
                    uf.union(by_key[key], comp_id[k])
                else:
                    by_key[key] = comp_id[k]
        merged = uf.components()
        comps = {c: [k for cid in cids for k in comps[cid]] for c, cids in merged.items()}
    comp_split = v2.assign_groups_to_splits(comps, {"train": 1 - args.val_fraction - args.test_fraction, "val": args.val_fraction, "test": args.test_fraction}, args.seed)
    comp_of = {k: c for c, ks in comps.items() for k in ks}
    n = 0
    for key in sorted(items):
        it = items[key]
        split = comp_split[comp_of[key]]
        w0, h0 = it["size"]
        stem = f"{domain}_{name}_{n:05d}"
        dst = os.path.join(out, "images", split, stem + ".jpg")
        transform, w, h = save_image(cv2.imread(it["path"]), dst, args.original_max_side)
        elines = v2.xyxy_to_yolo_lines(it["boxes"], w0, h0)
        write_labels(os.path.join(out, "labels", split, stem + ".txt"), elines)
        rows_out.append({"file": f"images/{split}/{stem}.jpg", "split": split, "domain": domain, "kind": "photo", "source_dataset": name,
                         "source_id": key, "annotation_id": it["ann"], "group": f"{name}:{comp_of[key]}", "boxes": len(elines),
                         "verification": verification, "transform": ";".join(["copied_from_source"] + transform), "sha256": v2.sha256_file(dst),
                         "license": src.get("license", "UNSPECIFIED"), "width": w, "height": h})
        n += 1
    return n


# ------------------------------------------------------------------------------------------- benchmark guard
def benchmark_hashes(bench_dir: str) -> dict:
    out = {}
    if not bench_dir or not os.path.isdir(bench_dir):
        return out
    mf = os.path.join(bench_dir, "manifest.csv")
    paths = []
    if os.path.exists(mf):
        with open(mf, encoding="utf-8") as fh:
            paths = [os.path.join(bench_dir, r["file"]) for r in csv.DictReader(fh)]
    else:
        paths = [os.path.join(bench_dir, f) for f in pc.list_images(bench_dir)]
    for p in paths:
        im = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if im is not None:
            out[os.path.relpath(p, bench_dir)] = pc.dhash(im)
    return out


# ------------------------------------------------------------------------------------------- finishing
def write_lists_and_yaml(out: str, rows: list, mix: dict, max_repeat: int):
    by_split = collections.defaultdict(list)
    for r in rows:
        by_split[r["split"]].append(r)
    train = [r for r in by_split["train"] if r["kind"] in ("original", "crop_clean", "photo")]
    avail = collections.Counter(r["domain"] for r in train)
    plan = v2.mixture_repeats(dict(avail), mix, max_repeat)
    lines = []
    for r in train:
        lines += ["./" + r["file"]] * plan["repeats"].get(r["domain"], 1)
    with open(os.path.join(out, "train.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    # domain-aware validation list used by Ultralytics for checkpoint selection: all B/C validation images + an equal number of domain-A ones
    val = by_split["val"]
    bc = [r for r in val if r["domain"] in ("B", "C")]
    a = [r for r in val if r["domain"] == "A" and r["kind"] in ("crop_clean", "crop_v1")]
    a = sorted(a, key=lambda r: r["sha256"])[: max(len(bc), 40)]
    with open(os.path.join(out, "val_selection.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join("./" + r["file"] for r in bc + a) + "\n")
    for d in ("A", "B", "C", "D"):
        for sp in ("val", "test"):
            sel = [r for r in by_split[sp] if r["domain"] == d]
            if sel:
                with open(os.path.join(out, f"{sp}_domain_{d}.txt"), "w", encoding="utf-8") as fh:
                    fh.write("\n".join("./" + r["file"] for r in sel) + "\n")
    with open(os.path.join(out, "data.yaml"), "w", encoding="utf-8") as fh:
        fh.write("# Generated by scripts/prepare_mixed_v2_dataset.py (no absolute path: the Kaggle notebook injects `path`).\n"
                 "train: train.txt\nval: val_selection.txt\nnames:\n  0: chicken\n")
    return plan


def verify(out: str, rows: list, forbidden: dict, hash_distance: int) -> dict:
    problems = []
    comp_split = collections.defaultdict(set)
    for r in rows:
        comp_split[r["group"]].add(r["split"])
        if r["verification"] not in v2.TRAINABLE_VERIFICATIONS:
            problems.append(f"{r['file']}: verification {r['verification']}")
        if not os.path.exists(os.path.join(out, r["file"])):
            problems.append(f"missing image {r['file']}")
        lab = os.path.join(out, "labels", r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
        if not os.path.exists(lab):
            problems.append(f"missing label {lab}")
        else:
            n = len([ln for ln in open(lab, encoding="utf-8").read().splitlines() if ln.strip()])
            if n != int(r["boxes"]):
                problems.append(f"{r['file']}: manifest boxes {r['boxes']} != label rows {n}")
    # PIO group leakage: a V1 component is in one split only
    leaks = [g for g, s in comp_split.items() if len(s) > 1]
    problems += [f"group {g} spans {sorted(comp_split[g])}" for g in leaks]
    train_lines = [ln.strip()[2:] for ln in open(os.path.join(out, "train.txt"), encoding="utf-8") if ln.strip()]
    split_of = {r["file"]: r["split"] for r in rows}
    problems += [f"{f} in train.txt but is {split_of.get(f)}" for f in set(train_lines) if split_of.get(f) != "train"]
    shas = collections.defaultdict(set)
    for r in rows:
        if r["kind"] in ("original", "photo"):
            shas[r["sha256"]].add(r["split"])
    problems += [f"identical bytes in {sorted(s)}" for s in shas.values() if len(s) > 1]
    return {"problem_count": len(problems), "problems": problems[:50], "groups": len(comp_split), "groups_in_two_splits": len(leaks)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--v1", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "prepared", "poultryscan_mixed_v2"))
    ap.add_argument("--sources", default="", help="JSON registry of domain B / C sources (see docs/PIO_V2_DATASET_RESEARCH.md)")
    ap.add_argument("--benchmark", default="", help="independent smartphone benchmark folder: excluded from training; near-duplicates are removed")
    ap.add_argument("--mix", default="B=0.5,A=0.25,C=0.1,D=0.15", help="target training mixture (hypothesis, adjusted to availability)")
    ap.add_argument("--max-repeat", type=int, default=4)
    ap.add_argument("--original-max-side", type=int, default=1280)
    ap.add_argument("--crops-per-count", type=int, default=160)
    ap.add_argument("--val-crops-per-count", type=int, default=34)
    ap.add_argument("--test-crops-per-count", type=int, default=34)
    ap.add_argument("--val-fraction", type=float, default=0.15)
    ap.add_argument("--test-fraction", type=float, default=0.15)
    ap.add_argument("--hash-distance", type=int, default=6)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--force", action="store_true", help="replace an existing OUTPUT folder that this tool created")
    args = ap.parse_args()

    v1, out = os.path.abspath(args.v1), os.path.abspath(args.out)
    if os.path.commonpath([v1, out]) in (v1, out):
        raise SystemExit("Refusing: the V2 output must be a separate folder, not inside (or containing) the V1 dataset.")
    if os.path.exists(out):
        if not (args.force and os.path.exists(os.path.join(out, "preparation_report.json"))):
            raise SystemExit(f"{out} exists. Use --force to rebuild a folder this tool created.")
        shutil.rmtree(out)
    os.makedirs(out)
    t0 = time.time()
    mix = parse_mix(args.mix)
    rng = random.Random(args.seed)
    forbidden = benchmark_hashes(args.benchmark)
    rows, excluded = [], []
    report = {"tool": "scripts/prepare_mixed_v2_dataset.py", "seed": args.seed, "mix_target": mix, "benchmark_images_guarded": len(forbidden)}
    report["domain_A"] = collect_domain_a(v1, out, args, rng, rows, forbidden)
    report["external"] = {}
    if args.sources:
        for src in json.load(open(args.sources, encoding="utf-8"))["sources"]:
            report["external"][src["name"]] = collect_external(src, out, args, rows, forbidden, excluded)
    plan = write_lists_and_yaml(out, rows, mix, args.max_repeat)
    side = collections.Counter((r["split"]) for r in rows if r["domain"] in ("B", "C"))
    blockers = []
    if side["train"] < MIN_SIDE_VIEW_TRAIN:
        blockers.append(f"only {side['train']} side-view/app training images (need >= {MIN_SIDE_VIEW_TRAIN}, domains B+C)")
    if side["val"] < MIN_SIDE_VIEW_VAL:
        blockers.append(f"only {side['val']} side-view/app validation images (need >= {MIN_SIDE_VIEW_VAL})")
    if not forbidden:
        blockers.append("no independent human-verified smartphone benchmark was supplied (--benchmark)")
    report["training_readiness"] = {"ready": not blockers, "blockers": blockers,
                                    "note": "GEL/PIO alone (overhead/fixed camera) must not be trained on exclusively: confirmed domain shift."}
    with open(os.path.join(out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=v2.V2_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    unique = collections.Counter((r["split"], r["domain"], r["kind"]) for r in rows)
    report.update({"unique_images": {f"{s}/{d}/{k}": n for (s, d, k), n in sorted(unique.items())}, "mixture": plan,
                   "excluded_as_benchmark_duplicates": excluded, "verification": verify(out, rows, forbidden, args.hash_distance),
                   "seconds": round(time.time() - t0)})
    v2.write_json(os.path.join(out, "preparation_report.json"), report)
    print(json.dumps({k: report[k] for k in ("domain_A", "external", "mixture", "verification", "training_readiness")}, indent=2, default=str))
    return 1 if report["verification"]["problem_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
