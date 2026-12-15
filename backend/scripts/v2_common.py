"""Shared, dependency-light helpers for the mixed-domain V2 dataset tools (preparation, smartphone benchmark, comparison).

Pure functions so they are unit-tested on tiny fixtures (tests/test_v2_tools.py) without any real dataset. Nothing here writes to the
immutable source datasets.

Vocabulary
  domain        A = overhead / crowded poultry house (PIO), B = side / angled public photographs, C = verified PoultryScan application photos,
                S = the independent smartphone BENCHMARK (never trained on)
  verification  human_verified     a person checked every box (required for the benchmark and for domain C)
                source_curated     the boxes come from a published/public dataset (trusted, but not checked by us)
                unverified_proposal  model-proposed boxes nobody has checked: NEVER used for training or evaluation
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import random
import xml.etree.ElementTree as ET

V2_COLUMNS = ["file", "split", "domain", "kind", "source_dataset", "source_id", "annotation_id", "group", "boxes", "verification",
              "transform", "sha256", "license", "width", "height"]
VERIFICATIONS = ("human_verified", "source_curated", "unverified_proposal")
TRAINABLE_VERIFICATIONS = ("human_verified", "source_curated")
SPLITS = ("train", "val", "test")


# ------------------------------------------------------------------------------------------- files / hashes
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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
            self.parent[max(ra, rb)] = min(ra, rb)

    def components(self) -> dict:
        out = collections.defaultdict(list)
        for x in sorted(self.parent):
            out[self.find(x)].append(x)
        return dict(out)


def near_duplicate_components(hashes: dict, max_distance: int = 6, shas: dict | None = None) -> dict:
    """component id -> sorted ids. Two images share a component when byte-identical (`shas`) or when their perceptual hashes
    differ by at most `max_distance` bits. Split by component, never by image, to avoid leakage."""
    from pio_common import hamming
    ids = sorted(hashes)
    uf = UnionFind(ids)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if hamming(hashes[a], hashes[b]) <= max_distance:
                uf.union(a, b)
    if shas:
        by_sha = collections.defaultdict(list)
        for k, s in shas.items():
            by_sha[s].append(k)
        for group in by_sha.values():
            for other in group[1:]:
                uf.union(group[0], other)
    return uf.components()


# ------------------------------------------------------------------------------------------- annotation converters
def yolo_text_to_xyxy(text: str, w: int, h: int, keep_classes=None) -> list[tuple]:
    """YOLO lines `cls xc yc bw bh` (normalised) -> pixel boxes. Rows with a class outside `keep_classes` are skipped; invalid rows raise."""
    boxes = []
    for n, line in enumerate(text.splitlines(), 1):
        parts = line.split()
        if not parts:
            continue
        if len(parts) < 5:
            raise ValueError(f"line {n}: expected 5 fields, got {len(parts)}")
        cls = int(float(parts[0]))
        if keep_classes is not None and cls not in keep_classes:
            continue
        xc, yc, bw, bh = (float(v) for v in parts[1:5])
        if bw <= 0 or bh <= 0:
            raise ValueError(f"line {n}: non-positive box size")
        boxes.append(((xc - bw / 2) * w, (yc - bh / 2) * h, (xc + bw / 2) * w, (yc + bh / 2) * h))
    return boxes


def coco_to_boxes(coco: dict, category_names=None, skip_crowd: bool = True) -> dict:
    """COCO json dict -> {file_name: {"size": (w, h), "boxes": [xyxy...]}}. `category_names`: names to keep (case-insensitive); None keeps all.
    Boxes are COCO [x, y, w, h] in pixels. Segmentation-only annotations without a bbox are converted from the polygon."""
    keep = None
    if category_names is not None:
        wanted = {n.lower() for n in category_names}
        keep = {c["id"] for c in coco.get("categories", []) if c["name"].lower() in wanted}
    images = {im["id"]: im for im in coco.get("images", [])}
    out = {im["file_name"]: {"size": (im["width"], im["height"]), "boxes": []} for im in images.values()}
    for a in coco.get("annotations", []):
        if keep is not None and a["category_id"] not in keep:
            continue
        if skip_crowd and a.get("iscrowd"):
            continue
        im = images.get(a["image_id"])
        if im is None:
            continue
        box = a.get("bbox")
        if box and box[2] > 0 and box[3] > 0:
            x, y, bw, bh = box
            out[im["file_name"]]["boxes"].append((x, y, x + bw, y + bh))
        elif a.get("segmentation") and isinstance(a["segmentation"], list) and a["segmentation"]:
            pts = a["segmentation"][0]
            out[im["file_name"]]["boxes"].append(polygon_to_bbox(list(zip(pts[0::2], pts[1::2]))))
    return out


def voc_xml_to_xyxy(xml_text: str, names=None) -> tuple[tuple[int, int], list[tuple]]:
    """Pascal VOC xml -> ((w, h), boxes). `names` filters object names (case-insensitive)."""
    root = ET.fromstring(xml_text)
    size = root.find("size")
    w, h = int(float(size.findtext("width"))), int(float(size.findtext("height")))
    wanted = None if names is None else {n.lower() for n in names}
    boxes = []
    for obj in root.findall("object"):
        if wanted is not None and (obj.findtext("name") or "").lower() not in wanted:
            continue
        bb = obj.find("bndbox")
        x1, y1, x2, y2 = (float(bb.findtext(k)) for k in ("xmin", "ymin", "xmax", "ymax"))
        if x2 > x1 and y2 > y1:
            boxes.append((x1, y1, x2, y2))
    return (w, h), boxes


def polygon_to_bbox(points) -> tuple:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def mask_to_bbox(mask) -> tuple | None:
    """Binary mask (numpy 2-D) -> tight xyxy box, or None when empty."""
    import numpy as np
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return (float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1))


def xyxy_to_yolo_lines(boxes, w: int, h: int, cls: int = 0) -> list[str]:
    lines = []
    for x1, y1, x2, y2 in boxes:
        x1, y1, x2, y2 = max(0.0, x1), max(0.0, y1), min(float(w), x2), min(float(h), y2)
        if x2 - x1 <= 1 or y2 - y1 <= 1:
            continue
        lines.append(f"{cls} {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}")
    return lines


# ------------------------------------------------------------------------------------------- crop policy
def visible_fraction(box, win) -> float:
    iw, ih = min(box[2], win[2]) - max(box[0], win[0]), min(box[3], win[3]) - max(box[1], win[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    area = (box[2] - box[0]) * (box[3] - box[1])
    return iw * ih / area if area > 0 else 0.0


def strict_crop_plan(boxes, win, inside: float = 0.95, outside: float = 0.02, min_side_px: float = 8.0):
    """V2 'clean crop' policy: the window edge must not cut through any chicken.

    Every annotated chicken is either (a) at least `inside` visible (kept; clipped by at most a few pixels) or (b) at most `outside` visible
    (it does not intrude). Anything in between would be a half-visible bird: unlabeled-but-visible birds were the V1 crop problem, and
    YOLO training has no 'ignore region', so such windows are REJECTED instead of being labelled either way. Returns (boxes in window pixels, reject reason or None)."""
    kept = []
    for b in boxes:
        v = visible_fraction(b, win)
        if v <= outside:
            continue
        if v < inside:
            return [], "cuts_through_chicken"
        x1, y1 = max(b[0], win[0]) - win[0], max(b[1], win[1]) - win[1]
        x2, y2 = min(b[2], win[2]) - win[0], min(b[3], win[3]) - win[1]
        if x2 - x1 < min_side_px or y2 - y1 < min_side_px:
            return [], "too_small"
        kept.append((x1, y1, x2, y2))
    return kept, None


def window_iou(a, b) -> float:
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def propose_clean_crops(boxes, img_w, img_h, rng: random.Random, quota_left: dict, per_image_per_count: int = 2, attempts: int = 400,
                        heights=(200, 260, 340, 440, 560, 700), aspects=(4 / 3, 16 / 9), max_overlap: float = 0.3):
    """Clean-crop proposals for one image (see strict_crop_plan). Windows are anchored on a chicken but, unlike V1, the window is also
    nudged so its edges fall in gaps. Yields {win, boxes, count}; counts 1..6 only."""
    if not boxes:
        return
    taken, per_count = [], collections.Counter()
    for _ in range(attempts):
        if all(quota_left.get(n, 0) <= 0 or per_count[n] >= per_image_per_count for n in range(1, 7)):
            break
        anchor = rng.choice(boxes)
        ch = min(img_h, rng.choice(heights))
        cw = min(img_w, int(ch * rng.choice(aspects)))
        cx = (anchor[0] + anchor[2]) / 2 + rng.uniform(-0.45, 0.45) * cw
        cy = (anchor[1] + anchor[3]) / 2 + rng.uniform(-0.45, 0.45) * ch
        x1, y1 = int(min(max(0, cx - cw / 2), img_w - cw)), int(min(max(0, cy - ch / 2), img_h - ch))
        win = (x1, y1, x1 + cw, y1 + ch)
        kept, reason = strict_crop_plan(boxes, win)
        n = len(kept)
        if reason or not 1 <= n <= 6 or quota_left.get(n, 0) <= 0 or per_count[n] >= per_image_per_count:
            continue
        if any(window_iou(win, t) > max_overlap for t in taken):
            continue
        taken.append(win)
        per_count[n] += 1
        quota_left[n] -= 1
        yield {"win": win, "boxes": kept, "count": n}


# ------------------------------------------------------------------------------------------- mixture
def mixture_repeats(available: dict, target: dict, max_repeat: int = 4) -> dict:
    """How many times each domain's TRAINING images are listed so the training stream approaches `target` fractions.

    Repeating a training image is within-train oversampling (documented, never applied to val/test and never counted as unique photographs).
    Returns {"repeats": {domain: int}, "unique": available, "effective": {domain: images}, "achieved": {domain: fraction},
    "target": target, "notes": [...]}. When a domain is too small to reach its target even at `max_repeat`, the achieved fraction is reported
    honestly instead of being forced."""
    domains = [d for d in target if target[d] > 0]
    notes = []
    present = [d for d in domains if available.get(d, 0) > 0]
    for d in domains:
        if available.get(d, 0) == 0:
            notes.append(f"domain {d} has no training images: its {target[d]:.0%} share cannot be met")
    if not present:
        return {"repeats": {}, "unique": dict(available), "effective": {}, "achieved": {}, "target": target, "notes": notes}
    # choose the total T that lets the most data-poor domain hit its target at <= max_repeat, then repeat the others down to their share
    best = None
    for repeat_cap in range(1, max_repeat + 1):
        reps = {}
        total = max(available[d] * repeat_cap / target[d] for d in present)          # smallest stream size such that no domain needs more than repeat_cap
        for d in present:
            reps[d] = max(1, min(max_repeat, round(total * target[d] / available[d])))
        eff = {d: available[d] * reps[d] for d in present}
        s = sum(eff.values())
        err = sum(abs(eff[d] / s - target[d] / sum(target[x] for x in present)) for d in present)
        if best is None or err < best[0] - 1e-9:
            best = (err, reps, eff)
    _, reps, eff = best
    s = sum(eff.values())
    achieved = {d: eff[d] / s for d in present}
    for d in present:
        want = target[d] / sum(target[x] for x in present)
        if abs(achieved[d] - want) > 0.05:
            notes.append(f"domain {d}: achieved {achieved[d]:.0%} vs target {want:.0%} (limited by available images and max_repeat={max_repeat})")
    return {"repeats": reps, "unique": {d: available.get(d, 0) for d in domains}, "effective": eff, "achieved": achieved, "target": target, "notes": notes}


# ------------------------------------------------------------------------------------------- leakage guards
def forbidden_overlap(candidates: dict, forbidden: dict, max_distance: int = 6) -> list[tuple[str, str, int]]:
    """candidate id -> forbidden id pairs whose perceptual hashes are within `max_distance` (near-duplicates of benchmark photographs).
    `candidates` / `forbidden`: id -> dhash int."""
    from pio_common import hamming
    hits = []
    for c, hc in candidates.items():
        for f, hf in forbidden.items():
            d = hamming(hc, hf)
            if d <= max_distance:
                hits.append((c, f, d))
    return hits


def assign_groups_to_splits(components: dict, fractions: dict, seed: int) -> dict:
    """component id -> split, whole components only, deterministic; shares approach `fractions` by IMAGE count. Components larger than the
    smallest target split could ever hold go to train."""
    total = sum(len(v) for v in components.values())
    rng = random.Random(seed)
    ids = sorted(components)
    rng.shuffle(ids)
    smallest = min(f for f in fractions.values() if f > 0) * total
    ids.sort(key=lambda c: -len(components[c]) if len(components[c]) > smallest else 0)
    filled = {s: 0 for s in fractions}
    out = {}
    for cid in ids:
        size = len(components[cid])
        choice = "train" if size > smallest else max(fractions, key=lambda s: (fractions[s] * total - filled[s]) / max(1.0, fractions[s] * total))
        out[cid] = choice
        filled[choice] += size
    return out


def write_json(path: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)
