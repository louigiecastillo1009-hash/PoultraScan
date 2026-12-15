"""Shared, dependency-light helpers for the PIO dataset tools (audit, preparation, evaluation).

Pure functions where possible so they are unit-tested without the 1.6 GB dataset (tests/test_pio_tools.py).
The PIO dataset is IMMUTABLE source data: nothing in here writes to it.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

import numpy as np

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
COORD_TOLERANCE = 1e-3          # normalised coordinates may overshoot [0, 1] by this much (rounding in the annotation tool)
COUNT_BUCKETS = [("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4", 4, 4), ("5", 5, 5), ("6", 6, 6),
                 ("7-10", 7, 10), ("11-20", 11, 20), ("21-50", 21, 50), (">50", 51, 10**9)]


# --------------------------------------------------------------------------------------------- file naming
_PREFIX = re.compile(r"^(?P<env>[A-Za-z])-(?:W(?P<week>\d+)-)?(?P<val>V)?(?P<num>\d+)$")
_ENV = {"C": "commercial", "P": "prototype"}


def parse_stem(stem: str) -> dict:
    """`C-W3-0042` / `C-W3-V0007` / `P-W1-0001` -> environment, week, running number. Unknown shapes (e.g. the
    undocumented `K-…` files, or the 2025 test `5_2025_D02_<timestamp>_frame<n>`) are reported, never guessed."""
    m = _PREFIX.match(stem)
    if m:
        env = _ENV.get(m["env"].upper(), "undocumented:" + m["env"].upper())
        week = int(m["week"]) if m["week"] else None
        return {"environment": env, "week": week, "number": int(m["num"]), "prefix": f"{m['env'].upper()}-W{week}" if week else m["env"].upper(),
                "documented": m["env"].upper() in _ENV and week is not None}
    t = re.match(r"^(?P<a>\d+)_(?P<year>\d{4})_(?P<house>D\d+)_(?P<stamp>\d{14})_frame(?P<frame>\d+)$", stem)
    if t:
        return {"environment": "test-2025", "week": None, "number": int(t["frame"]), "prefix": f"{t['house']}",
                "house": t["house"], "captured": t["stamp"], "documented": False}
    return {"environment": "unknown", "week": None, "number": None, "prefix": None, "documented": False}


def group_key(stem: str) -> str:
    """Acquisition group used to keep related frames in one split: environment + week (the only provenance the
    dataset documents; consecutive numbers inside it are very likely neighbouring video frames)."""
    info = parse_stem(stem)
    return info["prefix"] or "unknown"


def source_stem(stem: str) -> str:
    """The original image id of a derived file (`C-W1-0001__crop03` -> `C-W1-0001`)."""
    return stem.split("__", 1)[0]


# --------------------------------------------------------------------------------------------- labels
@dataclass
class LabelReport:
    rows: list = field(default_factory=list)          # [(cls, xc, yc, w, h)] of VALID rows
    problems: list = field(default_factory=list)      # [(line_no, code, detail)]
    duplicates: int = 0                                # near-identical boxes in the same file

    @property
    def empty(self) -> bool:
        return not self.rows and not self.problems


def box_iou_norm(a, b) -> float:
    ax1, ay1, ax2, ay2 = a[0] - a[2] / 2, a[1] - a[3] / 2, a[0] + a[2] / 2, a[1] + a[3] / 2
    bx1, by1, bx2, by2 = b[0] - b[2] / 2, b[1] - b[3] / 2, b[0] + b[2] / 2, b[1] + b[3] / 2
    iw, ih = min(ax2, bx2) - max(ax1, bx1), min(ay2, by2) - max(ay1, by1)
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter)


def parse_label_text(text: str, allowed_classes=(0,), duplicate_iou: float = 0.95) -> LabelReport:
    """Validate YOLO detection rows `class x_center y_center width height` (normalised)."""
    rep = LabelReport()
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 5:
            rep.problems.append((no, "unexpected_format", f"{len(parts)} fields (segmentation polygon or malformed)"))
            continue
        try:
            cls_f = float(parts[0])
            xc, yc, w, h = (float(p) for p in parts[1:])
        except ValueError:
            rep.problems.append((no, "non_numeric", line[:60]))
            continue
        if cls_f != int(cls_f) or int(cls_f) not in allowed_classes:
            rep.problems.append((no, "invalid_class", parts[0]))
            continue
        if not all(np.isfinite(v) for v in (xc, yc, w, h)):
            rep.problems.append((no, "invalid_coordinates", line[:60]))
            continue
        if w <= 0 or h <= 0:
            rep.problems.append((no, "invalid_box_size", f"w={w} h={h}"))
            continue
        if not (-COORD_TOLERANCE <= xc <= 1 + COORD_TOLERANCE and -COORD_TOLERANCE <= yc <= 1 + COORD_TOLERANCE) or w > 1 + COORD_TOLERANCE or h > 1 + COORD_TOLERANCE:
            rep.problems.append((no, "invalid_coordinates", f"xc={xc} yc={yc} w={w} h={h}"))
            continue
        if xc - w / 2 < -COORD_TOLERANCE or xc + w / 2 > 1 + COORD_TOLERANCE or yc - h / 2 < -COORD_TOLERANCE or yc + h / 2 > 1 + COORD_TOLERANCE:
            rep.problems.append((no, "box_outside_image", f"xc={xc} yc={yc} w={w} h={h}"))
            continue
        row = (int(cls_f), xc, yc, w, h)
        if any(box_iou_norm(row[1:], prev[1:]) >= duplicate_iou for prev in rep.rows):
            rep.duplicates += 1
        rep.rows.append(row)
    return rep


def read_label_file(path: str, **kw) -> LabelReport:
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return parse_label_text(fh.read(), **kw)


# --------------------------------------------------------------------------------------------- inventory
def list_images(folder: str) -> list[str]:
    if not os.path.isdir(folder):
        return []
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(IMAGE_EXTS))


def pair_split(images_dir: str, labels_dir: str) -> dict:
    """Match images with label files by stem. Returns lists of stems for every pairing outcome."""
    imgs = {os.path.splitext(f)[0]: f for f in list_images(images_dir)}
    labs = {os.path.splitext(f)[0]: f for f in os.listdir(labels_dir) if f.lower().endswith(".txt") and f != "classes.txt"} \
        if os.path.isdir(labels_dir) else {}
    return {
        "images": imgs, "labels": labs,
        "paired": sorted(set(imgs) & set(labs)),
        "image_without_label": sorted(set(imgs) - set(labs)),
        "label_without_image": sorted(set(labs) - set(imgs)),
    }


def count_bucket(n: int) -> str:
    for name, lo, hi in COUNT_BUCKETS:
        if lo <= n <= hi:
            return name
    return ">50"


def count_distribution(counts) -> dict:
    out = {name: 0 for name, _, _ in COUNT_BUCKETS}
    for n in counts:
        out[count_bucket(int(n))] += 1
    return out


# --------------------------------------------------------------------------------------------- perceptual hash
def dhash(gray: np.ndarray, size: int = 8) -> int:
    """64-bit difference hash of a grayscale image (robust to JPEG noise and small brightness changes)."""
    import cv2
    small = cv2.resize(gray, (size + 1, size), interpolation=cv2.INTER_AREA)
    bits = (small[:, 1:] > small[:, :-1]).flatten()
    value = 0
    for b in bits:
        value = (value << 1) | int(b)
    return value


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def near_duplicate_pairs(hashes: dict, max_distance: int = 4) -> list[tuple[str, str, int]]:
    """All pairs (stem_a, stem_b, distance) with Hamming distance <= max_distance. O(n^2), fine for ~10^3-10^4 images."""
    keys = sorted(hashes)
    arr = np.array([hashes[k] for k in keys], dtype=np.uint64)
    pairs = []
    for i in range(len(keys) - 1):
        x = arr[i] ^ arr[i + 1:]
        # popcount of uint64 via byte view
        dist = np.unpackbits(x.view(np.uint8).reshape(-1, 8), axis=1).sum(axis=1)
        for j in np.nonzero(dist <= max_distance)[0]:
            pairs.append((keys[i], keys[i + 1 + int(j)], int(dist[j])))
    return pairs
