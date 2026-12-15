"""Read-only audit of the extracted PIO dataset (images + YOLO labels + separate test images).

    python scripts/audit_pio_dataset.py                       # defaults: datasets/PIO -> docs/pio/
    python scripts/audit_pio_dataset.py --root datasets/PIO --out docs/pio --near-dup-distance 4

Nothing in the dataset is modified. Outputs `pio_dataset_audit.json` (machine readable) and
`pio_dataset_audit.md` (human readable). Every number is computed from the files on disk; nothing is assumed.

What it checks: image validity, exact and near duplicates (within and ACROSS splits - the leakage question),
resolutions, annotation format, class ids, coordinates, boxes outside the image, duplicate boxes, missing pairs,
chickens per image (including the 1-6 chicken use case), box-size distribution, brightness spread, and the
acquisition groups that can be derived from the documented file prefixes.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

import pio_common as pc  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pct(values, q):
    return float(np.percentile(values, q)) if len(values) else None


def read_image_info(path: str):
    """(width, height, mean_brightness, dhash) or None when the file cannot be decoded."""
    data = cv2.imread(path, cv2.IMREAD_COLOR)
    if data is None or data.size == 0:
        return None
    gray = cv2.cvtColor(data, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    return w, h, float(gray.mean()), pc.dhash(gray)


def audit_split(name: str, images_dir: str, labels_dir: str | None, allowed=(0,)) -> dict:
    t0 = time.time()
    pairing = pc.pair_split(images_dir, labels_dir) if labels_dir else {
        "images": {os.path.splitext(f)[0]: f for f in pc.list_images(images_dir)}, "labels": {}, "paired": [],
        "image_without_label": [], "label_without_image": []}
    res = {"name": name, "images_dir": images_dir, "labels_dir": labels_dir, "has_labels": bool(labels_dir)}
    stems = sorted(pairing["images"])
    res["image_files"] = len(stems)
    res["label_files"] = len(pairing["labels"])
    res["images_without_label"] = pairing["image_without_label"]
    res["labels_without_image"] = pairing["label_without_image"]

    corrupted, sizes, brightness, hashes, sha = [], {}, [], {}, collections.defaultdict(list)
    formats = collections.Counter()
    for stem in stems:
        path = os.path.join(images_dir, pairing["images"][stem])
        formats[os.path.splitext(path)[1].lower()] += 1
        info = read_image_info(path)
        if info is None:
            corrupted.append(stem)
            continue
        w, h, bright, dh = info
        sizes[stem] = (w, h)
        brightness.append(bright)
        hashes[stem] = dh
        sha[sha256(path)].append(stem)
    res["valid_images"] = len(sizes)
    res["corrupted_images"] = corrupted
    res["file_formats"] = dict(formats)
    res["resolutions"] = dict(collections.Counter(f"{w}x{h}" for w, h in sizes.values()).most_common())
    res["aspect_ratios"] = dict(collections.Counter(round(w / h, 2) for w, h in sizes.values()).most_common(8))
    res["exact_duplicate_groups"] = [v for v in sha.values() if len(v) > 1]
    res["brightness_mean_percentiles"] = {q: pct(brightness, q) for q in (0, 5, 25, 50, 75, 95, 100)}
    res["_hashes"] = hashes

    if labels_dir:
        counts, per_stem, problems = {}, {}, collections.Counter()
        problem_examples = collections.defaultdict(list)
        empty, dup_boxes, instances = [], 0, 0
        box_frac, box_px_long, box_area = [], [], []
        touching_edge = 0
        for stem in pairing["paired"]:
            rep = pc.read_label_file(os.path.join(labels_dir, pairing["labels"][stem]), allowed_classes=allowed)
            per_stem[stem] = len(rep.rows)
            counts[stem] = len(rep.rows)
            instances += len(rep.rows)
            dup_boxes += rep.duplicates
            if not rep.rows and not rep.problems:
                empty.append(stem)
            for line_no, code, detail in rep.problems:
                problems[code] += 1
                if len(problem_examples[code]) < 5:
                    problem_examples[code].append(f"{stem}:{line_no} {detail}")
            wh = sizes.get(stem)
            for _, xc, yc, w, h in rep.rows:
                box_area.append(w * h)
                box_frac.append(max(w, h))
                if wh:
                    box_px_long.append(max(w * wh[0], h * wh[1]))
                if xc - w / 2 <= 0.002 or yc - h / 2 <= 0.002 or xc + w / 2 >= 0.998 or yc + h / 2 >= 0.998:
                    touching_edge += 1
        res["annotation_files_parsed"] = len(pairing["paired"])
        res["empty_annotation_files"] = empty
        res["chicken_instances"] = instances
        res["annotation_problems"] = dict(problems)
        res["annotation_problem_examples"] = dict(problem_examples)
        res["duplicate_boxes"] = dup_boxes
        res["boxes_touching_image_edge"] = touching_edge
        res["chickens_per_image"] = {
            "min": min(counts.values(), default=None), "median": statistics.median(counts.values()) if counts else None,
            "mean": round(statistics.mean(counts.values()), 2) if counts else None, "max": max(counts.values(), default=None)}
        res["count_distribution"] = pc.count_distribution(counts.values())
        in_range = sum(1 for n in counts.values() if 1 <= n <= 6)
        res["images_with_1_to_6_chickens"] = in_range
        res["share_images_1_to_6"] = round(100 * in_range / len(counts), 2) if counts else None
        res["box_size"] = {
            "long_side_fraction_percentiles": {q: pct(box_frac, q) for q in (1, 10, 50, 90, 99)},
            "long_side_pixels_percentiles": {q: pct(box_px_long, q) for q in (1, 10, 50, 90, 99)},
            "small_boxes_under_32px": int(sum(1 for v in box_px_long if v < 32)),
            "small_boxes_share_pct": round(100 * sum(1 for v in box_px_long if v < 32) / len(box_px_long), 2) if box_px_long else None,
        }
        res["_counts"] = counts

    groups = collections.Counter(pc.group_key(s) for s in stems)
    res["acquisition_groups"] = dict(sorted(groups.items()))
    res["environments"] = dict(collections.Counter(pc.parse_stem(s)["environment"] for s in stems))
    res["undocumented_prefix_files"] = sorted(s for s in stems if not pc.parse_stem(s)["documented"])[:50]
    res["undocumented_prefix_count"] = sum(1 for s in stems if not pc.parse_stem(s)["documented"])
    res["seconds"] = round(time.time() - t0, 1)
    return res


def cross_split_leakage(splits: dict, max_distance: int) -> dict:
    """Near-duplicate pairs between different splits (the leakage that matters) and within each split."""
    allh = {}
    for name, res in splits.items():
        for stem, h in res["_hashes"].items():
            allh[f"{name}/{stem}"] = h
    pairs = pc.near_duplicate_pairs(allh, max_distance)
    within, across = collections.Counter(), []
    for a, b, d in pairs:
        sa, sb = a.split("/", 1)[0], b.split("/", 1)[0]
        if sa == sb:
            within[sa] += 1
        else:
            across.append((a, b, d))
    exact = collections.defaultdict(list)
    return {"max_hamming_distance": max_distance, "near_duplicate_pairs_within_split": dict(within),
            "near_duplicate_pairs_across_splits": len(across),
            "across_split_examples": [{"a": a, "b": b, "distance": d} for a, b, d in across[:20]],
            "images_in_train_with_a_near_duplicate_in_val": len({a for a, b, _ in across if a.startswith("train/")} | {b for a, b, _ in across if b.startswith("train/")}),
            "images_in_val_with_a_near_duplicate_in_train": len({a for a, b, _ in across if a.startswith("val/")} | {b for a, b, _ in across if b.startswith("val/")})}


def sequence_adjacency(res: dict) -> dict:
    """Do consecutive running numbers within one acquisition group look like neighbouring video frames?"""
    stems = sorted(res["_hashes"])
    by_group = collections.defaultdict(list)
    for s in stems:
        info = pc.parse_stem(s)
        if info["number"] is not None:
            by_group[pc.group_key(s)].append((info["number"], s))
    close, total = 0, 0
    for items in by_group.values():
        items.sort()
        for (_, a), (_, b) in zip(items, items[1:]):
            total += 1
            if pc.hamming(res["_hashes"][a], res["_hashes"][b]) <= 10:
                close += 1
    return {"adjacent_pairs_checked": total, "adjacent_pairs_visually_similar_hamming_le_10": close,
            "share_pct": round(100 * close / total, 1) if total else None}


def strip_private(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def markdown(report: dict) -> str:
    L = []
    a = L.append
    a("# PIO dataset audit\n")
    a(f"Generated by `scripts/audit_pio_dataset.py` on {report['generated']} from `{report['root']}`. "
      "All numbers were computed from the files on disk. The dataset was only read.\n")
    a("## Documentation found\n")
    for k, v in report["documentation"].items():
        a(f"- **{k}**: {v}")
    a("")
    a("## Splits\n")
    a("| Split | Images | Valid | Corrupted | Label files | Chicken instances | Images with 1-6 chickens |")
    a("|---|---|---|---|---|---|---|")
    for s in report["splits"]:
        a(f"| {s['name']} | {s['image_files']} | {s['valid_images']} | {len(s['corrupted_images'])} | {s['label_files']} | "
          f"{s.get('chicken_instances', 'no labels')} | {str(s.get('images_with_1_to_6_chickens', 'n/a'))} ({s.get('share_images_1_to_6', 'n/a')}%) |")
    a("")
    for s in report["splits"]:
        a(f"## {s['name']}\n")
        a(f"- Resolutions: {s['resolutions']}")
        a(f"- Aspect ratios: {s['aspect_ratios']}; formats: {s['file_formats']}")
        a(f"- Mean brightness percentiles (0-255): {s['brightness_mean_percentiles']}")
        a(f"- Exact duplicate groups: {len(s['exact_duplicate_groups'])}")
        a(f"- Acquisition groups (documented prefix -> images): {s['acquisition_groups']}")
        a(f"- Undocumented file prefixes: {s['undocumented_prefix_count']} files, e.g. {s['undocumented_prefix_files'][:5]}")
        if s["has_labels"]:
            a(f"- Images without label: {len(s['images_without_label'])}; labels without image: {len(s['labels_without_image'])}; "
              f"empty label files: {len(s['empty_annotation_files'])}")
            a(f"- Annotation problems: {s['annotation_problems'] or 'none'} {s['annotation_problem_examples'] or ''}")
            a(f"- Duplicate boxes (IoU>=0.95 in one file): {s['duplicate_boxes']}; boxes touching an image edge: {s['boxes_touching_image_edge']}")
            a(f"- Chickens per image: {s['chickens_per_image']}")
            a(f"- Box long side as a fraction of the image: {s['box_size']['long_side_fraction_percentiles']}")
            a(f"- Box long side in pixels: {s['box_size']['long_side_pixels_percentiles']}; boxes under 32 px: "
              f"{s['box_size']['small_boxes_under_32px']} ({s['box_size']['small_boxes_share_pct']}%)")
            a("\n| Chickens per image | Images |\n|---|---|")
            for k, v in s["count_distribution"].items():
                a(f"| {k} | {v} |")
        else:
            a("- **No annotation files exist for this split**, so no accuracy metric can be computed on it.")
        a("")
    a("## Leakage analysis\n")
    lk = report["leakage"]
    a(f"- Near-duplicate threshold: dHash Hamming distance <= {lk['max_hamming_distance']}.")
    a(f"- Near-duplicate pairs within a split: {lk['near_duplicate_pairs_within_split']}")
    a(f"- **Near-duplicate pairs ACROSS splits: {lk['near_duplicate_pairs_across_splits']}** "
      f"(train images affected: {lk['images_in_train_with_a_near_duplicate_in_val']}, val images affected: {lk['images_in_val_with_a_near_duplicate_in_train']})")
    a(f"- Consecutive file numbers that look like neighbouring frames: {report['sequence_adjacency']}")
    a("")
    a("## Reading this report\n")
    for note in report["notes"]:
        a(f"- {note}")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.join(BACKEND, "datasets", "PIO"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "docs", "pio"))
    ap.add_argument("--near-dup-distance", type=int, default=4, help="dHash Hamming distance counted as near-identical")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    data = os.path.join(root, "data")
    if not os.path.isdir(data):
        print(f"Dataset not found at {root}", file=sys.stderr)
        return 2

    doc = {}
    for name in ("Readme.txt", "FilePrefixCode.xlsx"):
        doc[name] = "present" if os.path.exists(os.path.join(root, name)) else "missing"
    classes = os.path.join(data, "classes.txt")
    doc["classes.txt"] = open(classes, encoding="utf-8").read().strip() if os.path.exists(classes) else "missing"
    yaml_path = os.path.join(data, "dataset.yaml")
    doc["dataset.yaml"] = open(yaml_path, encoding="utf-8").read().replace("\n", " | ") if os.path.exists(yaml_path) else "missing"

    splits = {
        "train": audit_split("train", os.path.join(data, "images", "train"), os.path.join(data, "labels", "train")),
        "val": audit_split("val", os.path.join(data, "images", "val"), os.path.join(data, "labels", "val")),
    }
    test_dir = os.path.join(root, "Test 2025")
    labels_next_to_test = [f for f in os.listdir(test_dir) if f.lower().endswith(".txt")] if os.path.isdir(test_dir) else []
    splits["test_2025"] = audit_split("test_2025", test_dir, test_dir if labels_next_to_test else None)

    report = {
        "generated": time.strftime("%Y-%m-%d %H:%M"), "root": args.root, "documentation": doc,
        "class_mapping_verified_from_files": {"classes.txt": doc["classes.txt"], "label_class_ids_found": "see annotation_problems (only class 0 allowed)"},
        "splits": [strip_private(s) for s in splits.values()],
        "leakage": cross_split_leakage(splits, args.near_dup_distance),
        "sequence_adjacency": {n: sequence_adjacency(s) for n, s in splits.items()},
        "notes": [
            "Class 0 is named `Pollo` (Spanish for chicken) in classes.txt / dataset.yaml; the prepared dataset renames it `chicken` without changing ids.",
            "The official 2025 test folder ships WITHOUT annotation files unless the section above says otherwise: it can show behaviour (counts, boxes drawn) but cannot produce precision / recall / mAP.",
            "File prefixes document only environment (Commercial/Prototype) and week; they do not identify the source video, flock or session. Group-aware splitting can therefore only use environment + week, which is coarse.",
            "Near-duplicate detection uses a perceptual hash; it flags visually near-identical frames, not semantic identity.",
        ],
    }
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "pio_dataset_audit.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, default=str)
    with open(os.path.join(args.out, "pio_dataset_audit.md"), "w", encoding="utf-8") as fh:
        fh.write(markdown(report))
    print(f"Wrote {args.out}/pio_dataset_audit.json and .md")
    for s in report["splits"]:
        print(f"  {s['name']}: {s['image_files']} images, {s['valid_images']} valid, {s.get('chicken_instances', 'no labels')} instances")
    print("  near-duplicates across splits:", report["leakage"]["near_duplicate_pairs_across_splits"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
