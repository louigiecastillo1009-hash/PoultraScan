"""Prepare a leakage-resistant YOLO detection dataset from the extracted PIO dataset (the source is only READ).

    python scripts/prepare_pio_dataset.py                       # datasets/PIO -> datasets/prepared/pio_detection
    python scripts/prepare_pio_dataset.py --seed 7 --no-crops   # originals only
    python scripts/prepare_pio_dataset.py --dry-run             # plan + report, write nothing

What it does (all of it reproducible from --seed and safe to rerun):
  1. Reads the official train/val images and labels; drops invalid label rows (zero-width boxes) and counts them.
  2. Finds exact and near-identical frames (SHA-256 + perceptual hash) and groups them into connected COMPONENTS.
  3. Assigns whole components - never single images - to train / val / test, so neighbouring frames cannot sit on
     both sides of a split. (The official train/val split is NOT leakage-free; see docs/pio/pio_dataset_audit.md.)
  4. Optionally cuts annotation-aware CROPS that contain 1-6 chickens, from the source image's OWN split only.
  5. Writes images/, labels/, data.yaml, manifest.csv and preparation_report.json.

The official 2025 test images have no annotations, so they are copied unchanged into `unlabeled_test_2025/` for
qualitative checks only. They are never used for training, tuning or scored metrics.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import os
import random
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402

import pio_common as pc  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MARKER = ".prepared_by_prepare_pio_dataset"
SPLITS = ("train", "val", "test")


# ------------------------------------------------------------------------------------------- components / splits
class UnionFind:
    def __init__(self, items):
        self.parent = {i: i for i in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)   # deterministic root

    def components(self) -> dict:
        out = collections.defaultdict(list)
        for x in sorted(self.parent):
            out[self.find(x)].append(x)
        return dict(out)


def build_components(stems, hashes: dict, exact_groups, max_distance: int) -> dict:
    """component id -> sorted stems. Frames closer than `max_distance` (dHash) or byte-identical share a component."""
    uf = UnionFind(stems)
    for group in exact_groups:
        for other in group[1:]:
            uf.union(group[0], other)
    for a, b, _ in pc.near_duplicate_pairs({s: hashes[s] for s in stems}, max_distance):
        uf.union(a, b)
    return uf.components()


def assign_components(components: dict, fractions: dict, seed: int, giant_fraction: float = 0.08) -> dict:
    """component id -> split. Deterministic. Components bigger than `giant_fraction` of all images go to train
    (a split cannot be both leakage-free and balanced when one cluster is 17% of the data); the rest are placed
    greedily so each split approaches its target share of IMAGES."""
    total = sum(len(v) for v in components.values())
    rng = random.Random(seed)
    ids = sorted(components)
    rng.shuffle(ids)
    ids.sort(key=lambda c: -len(components[c]) if len(components[c]) > giant_fraction * total else 0)
    filled = {s: 0 for s in fractions}
    out = {}
    for cid in ids:
        size = len(components[cid])
        if size > giant_fraction * total:
            choice = "train"
        else:
            choice = max(fractions, key=lambda s: (fractions[s] * total - filled[s]) / max(1.0, fractions[s] * total))
        out[cid] = choice
        filled[choice] += size
    return out


# ------------------------------------------------------------------------------------------- crops
def to_pixels(rows, w, h):
    """Normalised (cls, xc, yc, bw, bh) rows -> pixel (x1, y1, x2, y2)."""
    return [((xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h) for _, xc, yc, bw, bh in rows]


def visible_fraction(box, win) -> float:
    iw = min(box[2], win[2]) - max(box[0], win[0])
    ih = min(box[3], win[3]) - max(box[1], win[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    area = (box[2] - box[0]) * (box[3] - box[1])
    return (iw * ih) / area if area > 0 else 0.0


def plan_crop(boxes, win, keep_visible=0.7, ignore_below=0.15, min_side_px=8.0):
    """Decide what a crop window contains. Returns (included boxes in crop pixel coords, reason or None).

    Policy (documented in the report): a chicken >= `keep_visible` inside the window is labelled with its box clipped
    to the window; one barely inside (< `ignore_below`) is a sliver that cannot be recognised and is ignored; anything in
    between is AMBIGUOUS (a visible but unlabelled or half-labelled bird) so the whole window is rejected."""
    included = []
    for b in boxes:
        v = visible_fraction(b, win)
        if v <= 0 or v < ignore_below:
            continue
        if v < keep_visible:
            return [], "ambiguous_partial_chicken"
        x1, y1 = max(b[0], win[0]) - win[0], max(b[1], win[1]) - win[1]
        x2, y2 = min(b[2], win[2]) - win[0], min(b[3], win[3]) - win[1]
        if x2 - x1 < min_side_px or y2 - y1 < min_side_px:
            return [], "clipped_too_small"
        included.append((x1, y1, x2, y2))
    return included, None


def to_label_lines(boxes_px, cw, ch, cls=0):
    lines = []
    for x1, y1, x2, y2 in boxes_px:
        xc, yc, bw, bh = (x1 + x2) / 2 / cw, (y1 + y2) / 2 / ch, (x2 - x1) / cw, (y2 - y1) / ch
        lines.append(f"{cls} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
    return lines


def window_iou(a, b) -> float:
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def propose_crops(boxes, img_w, img_h, rng, quota_left: dict, per_image_per_count=2, attempts=240,
                  heights=(180, 240, 300, 400, 520, 680), aspects=(4 / 3, 16 / 9), max_overlap=0.3):
    """Annotation-aware crop proposals for ONE image: windows anchored on a real chicken, accepted only when they hold
    1-6 labelled chickens and no ambiguous partial ones. Returns [{win, boxes, count}]. Crops of one image never
    overlap each other by more than `max_overlap` IoU, so they are not near-identical samples."""
    if not boxes:
        return []
    taken, per_count = [], collections.Counter()
    for _ in range(attempts):
        if all(quota_left.get(n, 0) <= 0 or per_count[n] >= per_image_per_count for n in range(1, 7)):
            break
        anchor = rng.choice(boxes)
        ch = min(img_h, rng.choice(heights))
        cw = min(img_w, int(ch * rng.choice(aspects)))
        cx = (anchor[0] + anchor[2]) / 2 + rng.uniform(-0.35, 0.35) * cw
        cy = (anchor[1] + anchor[3]) / 2 + rng.uniform(-0.35, 0.35) * ch
        x1 = int(min(max(0, cx - cw / 2), img_w - cw))
        y1 = int(min(max(0, cy - ch / 2), img_h - ch))
        win = (x1, y1, x1 + cw, y1 + ch)
        included, reason = plan_crop(boxes, win)
        n = len(included)
        if reason or not 1 <= n <= 6 or quota_left.get(n, 0) <= 0 or per_count[n] >= per_image_per_count:
            continue
        if any(window_iou(win, t) > max_overlap for t in taken):
            continue
        taken.append(win)
        per_count[n] += 1
        quota_left[n] -= 1
        yield_item = {"win": win, "boxes": included, "count": n}
        yield yield_item


# ------------------------------------------------------------------------------------------- io
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_hash_cache(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def prepare(args) -> dict:
    t0 = time.time()
    source, out = os.path.abspath(args.source), os.path.abspath(args.out)
    if os.path.commonpath([source, out]) == source:
        raise SystemExit("Refusing: the output directory must not be inside the immutable source dataset.")
    data = os.path.join(source, "data")
    records = {}
    dropped_rows = collections.Counter()
    for split in ("train", "val"):
        pairing = pc.pair_split(os.path.join(data, "images", split), os.path.join(data, "labels", split))
        for stem in pairing["paired"]:
            rep = pc.read_label_file(os.path.join(data, "labels", split, pairing["labels"][stem]))
            for _, code, _ in rep.problems:
                dropped_rows[code] += 1
            rows = rep.rows
            if not rows:
                continue
            records[stem] = {"stem": stem, "official_split": split, "group": pc.group_key(stem),
                             "image": os.path.join(data, "images", split, pairing["images"][stem]), "rows": rows}
    stems = sorted(records)

    cache_path = os.path.join(os.path.dirname(out), ".pio_hash_cache.json")   # outside `out`, so reruns and dry runs reuse it
    cache = load_hash_cache(cache_path)
    hashes, shas = {}, collections.defaultdict(list)
    for stem in stems:
        st = os.stat(records[stem]["image"])
        key = f"{st.st_size}:{int(st.st_mtime)}"
        hit = cache.get(stem)
        if hit and hit["key"] == key:
            h, s = int(hit["dhash"]), hit["sha"]
        else:
            h = pc.dhash(cv2.imread(records[stem]["image"], cv2.IMREAD_GRAYSCALE))
            s = sha256(records[stem]["image"])
            cache[stem] = {"key": key, "dhash": str(h), "sha": s}
        hashes[stem] = h
        shas[s].append(stem)
    exact_groups = [v for v in shas.values() if len(v) > 1]

    components = build_components(stems, hashes, exact_groups, args.hash_distance)
    fractions = {"train": 1 - args.val_fraction - args.test_fraction, "val": args.val_fraction, "test": args.test_fraction}
    comp_split = assign_components(components, fractions, args.seed)
    stem_split, stem_comp = {}, {}
    for cid, members in components.items():
        for s in members:
            stem_split[s], stem_comp[s] = comp_split[cid], cid

    # leakage guards: these must hold, otherwise the output is rejected
    for cid, members in components.items():
        assert len({stem_split[s] for s in members}) == 1, f"component {cid} spans several splits"
    official_leaks = sum(1 for m in components.values() if len({records[s]["official_split"] for s in m}) > 1)

    quotas = {"train": args.crops_per_count, "val": max(1, round(args.crops_per_count * args.val_fraction / (1 - args.val_fraction - args.test_fraction))),
              "test": max(1, round(args.crops_per_count * args.test_fraction / (1 - args.val_fraction - args.test_fraction)))}
    rng = random.Random(args.seed)
    plan = {"originals": [], "crops": []}
    crop_quota = {sp: {n: quotas[sp] for n in range(1, 7)} for sp in SPLITS}
    for stem in stems:
        plan["originals"].append(stem)
    if not args.no_crops:
        order = list(stems)
        rng.shuffle(order)
        for stem in order:
            rec = records[stem]
            im = cv2.imread(rec["image"], cv2.IMREAD_COLOR)
            if im is None:
                continue
            h, w = im.shape[:2]
            boxes = to_pixels(rec["rows"], w, h)
            for k, item in enumerate(propose_crops(boxes, w, h, rng, crop_quota[stem_split[stem]])):
                plan["crops"].append({"source": stem, "split": stem_split[stem], "index": k, **item})

    report = {
        "tool": "scripts/prepare_pio_dataset.py", "seed": args.seed, "hash_distance": args.hash_distance,
        "fractions": fractions, "crop_quota_per_count": quotas, "source": args.source, "output": args.out,
        "source_images_used": len(stems), "invalid_label_rows_dropped": dict(dropped_rows),
        "exact_duplicate_groups": len(exact_groups), "components": len(components),
        "largest_components": sorted((len(v) for v in components.values()), reverse=True)[:5],
        "official_split_components_that_mixed_train_and_val": official_leaks,
        "split_policy": "whole near-duplicate components are assigned to one split; crops stay in their source image's split",
        "crop_policy": {"keep_visible_fraction": 0.7, "ignore_below": 0.15, "rejects_ambiguous_partial_chickens": True,
                        "crop_native_pixels_no_resize": True, "max_crops_per_image_per_count": 2, "max_crop_overlap_iou": 0.3},
        "images_per_split": dict(collections.Counter(stem_split.values())),
        "crops_per_split": dict(collections.Counter(c["split"] for c in plan["crops"])),
        "crops_by_count": {sp: dict(sorted(collections.Counter(c["count"] for c in plan["crops"] if c["split"] == sp).items())) for sp in SPLITS},
        "crops_distinct_source_images": len({c["source"] for c in plan["crops"]}),
        "dry_run": bool(args.dry_run),
    }
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    json.dump(cache, open(cache_path, "w"))
    if args.dry_run:
        return report

    # ---- write (idempotent: only ever clears a directory this tool created)
    if os.path.exists(out):
        if not os.path.exists(os.path.join(out, MARKER)):
            if os.listdir(out):
                raise SystemExit(f"Refusing to write into non-empty {out}: it was not created by this tool.")
        else:
            for sub in ("images", "labels", "unlabeled_test_2025"):
                shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, MARKER), "w").write("safe to delete and regenerate\n")
    for sp in SPLITS:
        os.makedirs(os.path.join(out, "images", sp), exist_ok=True)
        os.makedirs(os.path.join(out, "labels", sp), exist_ok=True)

    manifest = []
    for stem in plan["originals"]:
        rec, sp = records[stem], stem_split[stem]
        ext = os.path.splitext(rec["image"])[1].lower()
        shutil.copyfile(rec["image"], os.path.join(out, "images", sp, stem + ext))
        with open(os.path.join(out, "labels", sp, stem + ".txt"), "w") as fh:
            fh.write("\n".join(f"0 {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}" for _, xc, yc, bw, bh in rec["rows"]) + "\n")
        manifest.append({"file": f"images/{sp}/{stem}{ext}", "kind": "original", "source": stem, "split": sp,
                         "official_split": rec["official_split"], "group": rec["group"], "component": stem_comp[stem],
                         "boxes": len(rec["rows"]), "crop_window": ""})
    by_source = collections.defaultdict(list)
    for c in plan["crops"]:
        by_source[c["source"]].append(c)
    for stem, items in by_source.items():
        im = cv2.imread(records[stem]["image"], cv2.IMREAD_COLOR)
        for c in items:
            x1, y1, x2, y2 = c["win"]
            name = f"{stem}__c{c['index']:02d}n{c['count']}"
            cv2.imwrite(os.path.join(out, "images", c["split"], name + ".jpg"), im[y1:y2, x1:x2], [cv2.IMWRITE_JPEG_QUALITY, 95])
            with open(os.path.join(out, "labels", c["split"], name + ".txt"), "w") as fh:
                fh.write("\n".join(to_label_lines(c["boxes"], x2 - x1, y2 - y1)) + "\n")
            manifest.append({"file": f"images/{c['split']}/{name}.jpg", "kind": "crop", "source": stem, "split": c["split"],
                             "official_split": records[stem]["official_split"], "group": records[stem]["group"],
                             "component": stem_comp[stem], "boxes": c["count"], "crop_window": f"{x1},{y1},{x2},{y2}"})

    test_dir = os.path.join(source, "Test 2025")
    if os.path.isdir(test_dir):
        dst = os.path.join(out, "unlabeled_test_2025")
        os.makedirs(dst, exist_ok=True)
        for f in pc.list_images(test_dir):
            shutil.copyfile(os.path.join(test_dir, f), os.path.join(dst, f))

    with open(os.path.join(out, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(manifest[0]))
        wr.writeheader()
        wr.writerows(manifest)
    with open(os.path.join(out, "data.yaml"), "w", encoding="utf-8") as fh:
        # No absolute `path`: Ultralytics then resolves everything relative to this file, so the same folder works on
        # Windows, Linux and a Kaggle input mount. (The notebook still writes its own yaml with the mounted path.)
        fh.write("# Generated by scripts/prepare_pio_dataset.py. Class id 0 is 'Pollo' in the source dataset.\n"
                 "train: images/train\nval: images/val\ntest: images/test\nnc: 1\nnames:\n  0: chicken\n")
    report["verification"] = verify_prepared(out)
    report["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(out, "preparation_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return report


def verify_prepared(out: str) -> dict:
    """Re-read the OUTPUT and prove the guarantees (rather than trusting the in-memory plan)."""
    split_of_source, problems, counts = {}, [], collections.Counter()
    with open(os.path.join(out, "manifest.csv"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    comp_splits = collections.defaultdict(set)
    for r in rows:
        prev = split_of_source.setdefault(r["source"], r["split"])
        if prev != r["split"]:
            problems.append(f"source {r['source']} appears in {prev} and {r['split']}")
        comp_splits[r["component"]].add(r["split"])
        img = os.path.join(out, r["file"])
        lab = os.path.join(out, "labels", r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
        if not os.path.exists(img) or not os.path.exists(lab):
            problems.append(f"missing pair for {r['file']}")
            continue
        rep = pc.read_label_file(lab)
        if rep.problems or len(rep.rows) != int(r["boxes"]):
            problems.append(f"label problem in {r['file']}: {rep.problems[:1]} rows={len(rep.rows)} manifest={r['boxes']}")
        counts[r["split"]] += 1
    problems += [f"component {c} spans {sorted(s)}" for c, s in comp_splits.items() if len(s) > 1]
    return {"files_checked": len(rows), "per_split": dict(counts), "problems": problems[:20], "problem_count": len(problems),
            "no_source_image_in_two_splits": not any("appears in" in p for p in problems),
            "no_component_in_two_splits": not any(p.startswith("component") for p in problems)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", default=os.path.join(BACKEND, "datasets", "PIO"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "prepared", "pio_detection"))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--hash-distance", type=int, default=6, help="dHash Hamming distance treated as the same scene")
    ap.add_argument("--val-fraction", type=float, default=0.15)
    ap.add_argument("--test-fraction", type=float, default=0.15)
    ap.add_argument("--crops-per-count", type=int, default=150, help="train crops wanted for each of 1..6 chickens")
    ap.add_argument("--no-crops", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    report = prepare(args)
    print(json.dumps({k: v for k, v in report.items() if k not in ("crop_policy",)}, indent=2))
    return 0 if not report.get("verification", {}).get("problem_count") else 1


if __name__ == "__main__":
    raise SystemExit(main())
