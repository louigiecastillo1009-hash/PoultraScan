"""Read-only audit of the GEL Broiler Chicken dataset (Roboflow gel/broiler-chicken-hh3fw v8). Never modifies it.

    python scripts/audit_gel_dataset.py [--root datasets/GEL] [--out docs/gel] [--sheets 3]

Measures structure, label validity, box and count distributions, exact and near duplicates, acquisition groups
(camera + day, parsed from the file names) and cross-split leakage, and writes reviewable contact sheets with the boxes
drawn so camera domain and annotation quality can be judged by EYE, not assumed from the dataset description.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import random
import re
import statistics as st

import cv2
import numpy as np

SPLITS = ("train", "valid", "test")
NAME = re.compile(r"^rpi_(\d{8})_(\d{4})_cam_(\d+)_", re.I)


def dhash(img, size=16) -> int:
    g = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (size + 1, size), interpolation=cv2.INTER_AREA)
    bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def read_labels(path: str):
    rows, bad = [], []
    if not os.path.exists(path):
        return None, ["missing label file"]
    for i, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        if not line.strip():
            continue
        p = line.split()
        try:
            cls, x, y, w, h = int(p[0]), *map(float, p[1:5])
            if len(p) != 5 or cls != 0 or not (0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1):
                raise ValueError
            if x - w / 2 < -1e-3 or x + w / 2 > 1 + 1e-3 or y - h / 2 < -1e-3 or y + h / 2 > 1 + 1e-3:
                bad.append(f"line {i}: box outside image")
            rows.append((x, y, w, h))
        except (ValueError, IndexError):
            bad.append(f"line {i}: invalid row")
    return rows, bad


def audit(root: str, sheets: int, out: str) -> dict:
    report = {"root": root, "splits": {}, "problems": {}, "meta": {}}
    yaml_path = os.path.join(root, "data.yaml")
    report["meta"]["data_yaml"] = open(yaml_path, encoding="utf-8").read() if os.path.exists(yaml_path) else None
    items = []                                           # (split, name, path, boxes)
    for split in SPLITS:
        imgs = sorted(os.listdir(os.path.join(root, split, "images")))
        labels = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(root, split, "labels"))}
        stems = {os.path.splitext(f)[0] for f in imgs}
        report["splits"][split] = {"images": len(imgs), "labels": len(labels), "images_without_label": len(stems - labels),
                                   "labels_without_image": len(labels - stems)}
        for f in imgs:
            stem = os.path.splitext(f)[0]
            boxes, bad = read_labels(os.path.join(root, split, "labels", stem + ".txt"))
            if bad:
                report["problems"].setdefault(f"{split}/{f}", []).extend(bad)
            items.append((split, f, os.path.join(root, split, "images", f), boxes or []))
    sha, hashes, dims, groups = {}, {}, collections.Counter(), collections.defaultdict(set)
    per_split_counts = collections.defaultdict(list)
    areas, aspects, big_edge = [], [], 0
    for split, f, path, boxes in items:
        img = cv2.imread(path)
        if img is None:
            report["problems"].setdefault(f"{split}/{f}", []).append("unreadable image")
            continue
        h, w = img.shape[:2]
        dims[(w, h)] += 1
        sha.setdefault(hashlib.sha256(open(path, "rb").read()).hexdigest(), []).append(f"{split}/{f}")
        hashes[f"{split}/{f}"] = dhash(img)
        m = NAME.match(f)
        groups[(m.group(1), m.group(3)) if m else ("unparsed", f)].add(split)
        per_split_counts[split].append(len(boxes))
        for (_x, _y, bw, bh) in boxes:
            areas.append(bw * bh)
            aspects.append((bw * w) / max(1e-6, bh * h))
    allc = [c for v in per_split_counts.values() for c in v]
    report["totals"] = {"images": len(items), "chicken_boxes": sum(allc), "empty_label_images": sum(c == 0 for c in allc),
                        "image_sizes": {f"{w}x{h}": n for (w, h), n in dims.most_common(6)}}
    report["chickens_per_image"] = {s: {"mean": round(st.mean(v), 1), "median": st.median(v), "max": max(v),
                                        "share_1_to_6": round(sum(1 <= c <= 6 for c in v) / len(v), 3),
                                        "share_over_6": round(sum(c > 6 for c in v) / len(v), 3)} for s, v in per_split_counts.items()}
    q = lambda xs, p: round(sorted(xs)[int(p * (len(xs) - 1))], 4)
    report["box_area_fraction"] = {p: q(areas, p / 100) for p in (5, 25, 50, 75, 95)}
    report["box_aspect_w_over_h"] = {p: q(aspects, p / 100) for p in (5, 50, 95)}
    exact = [v for v in sha.values() if len(v) > 1]
    report["exact_duplicate_groups"] = len(exact)
    # near duplicates: dHash Hamming <= 6 of 256 bits (sorted by hash prefix buckets to stay cheap)
    names = list(hashes)
    near_pairs, cross = 0, 0
    buckets = collections.defaultdict(list)
    for n in names:
        buckets[hashes[n] >> 200].append(n)
    for bucket in buckets.values():
        for i in range(len(bucket)):
            for j in range(i + 1, len(bucket)):
                if hamming(hashes[bucket[i]], hashes[bucket[j]]) <= 6:
                    near_pairs += 1
                    cross += bucket[i].split("/")[0] != bucket[j].split("/")[0]
    report["near_duplicates"] = {"pairs_within_same_bucket_search": near_pairs, "pairs_across_splits": cross,
                                 "note": "bucketed dHash search: a LOWER BOUND on near duplicates"}
    parsed = {k: v for k, v in groups.items() if k[0] != "unparsed"}
    report["acquisition_groups"] = {"parsed_groups(camera, day)": len(parsed), "unparsed_files": len(groups) - len(parsed),
                                    "groups_present_in_more_than_one_split": sum(len(v) > 1 for v in parsed.values()),
                                    "cameras": len({k[1] for k in parsed}), "days": len({k[0] for k in parsed})}
    # contact sheets of a seeded random sample, boxes drawn, for human review of camera domain and annotation quality
    os.makedirs(out, exist_ok=True)
    rng = random.Random(7)
    sample = rng.sample(items, min(len(items), sheets * 12))
    report["contact_sheets"] = []
    for s in range(sheets):
        tiles = []
        for split, f, path, boxes in sample[s * 12:(s + 1) * 12]:
            img = cv2.imread(path)
            h, w = img.shape[:2]
            for (x, y, bw, bh) in boxes:
                cv2.rectangle(img, (int((x - bw / 2) * w), int((y - bh / 2) * h)), (int((x + bw / 2) * w), int((y + bh / 2) * h)), (0, 255, 0), max(2, w // 300))
            tile = cv2.resize(img, (480, 360))
            cv2.putText(tile, f"{split} n={len(boxes)} {f[:22]}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
            tiles.append(tile)
        while len(tiles) < 12:
            tiles.append(np.zeros((360, 480, 3), np.uint8))
        sheet = np.vstack([np.hstack(tiles[r * 4:(r + 1) * 4]) for r in range(3)])
        name = os.path.join(out, f"gel_contact_sheet_{s + 1}.jpg")
        cv2.imwrite(name, sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
        report["contact_sheets"].append(name)
    report["problem_count"] = len(report["problems"])
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="datasets/GEL")
    ap.add_argument("--out", default="docs/gel")
    ap.add_argument("--sheets", type=int, default=3)
    args = ap.parse_args()
    report = audit(args.root, args.sheets, args.out)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "gel_audit.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k not in ("problems", "meta")}, indent=1)[:3500])
    print("problem files:", report["problem_count"])


if __name__ == "__main__":
    main()
