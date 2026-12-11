"""Feasibility run on the Cobb Avian photos: what can the existing detector + pixel features support?

Processes ONE archive at a time (extract to research_local/tmp, detect, delete) so the 3.6 GB dataset
is never fully unpacked, and never modifies the dataset folder. Writes research_local/cobb_detections.csv
(one row per photo).

IMPORTANT: the weight label is the archive/folder number interpreted as grams. That is an INFERENCE
(it rises with capture date, Spearman ~0.89) and is NOT stated by the dataset's documentation.
The features here are PIXELS. They are not physical lengths and must not be used as body_length_cm /
body_width_cm.

Usage (from backend/):
    python scripts/cobb_feasibility.py "<folder with the .rar files>"
"""
from __future__ import annotations

import csv
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from scan_cv.config import load_params  # noqa: E402
from scan_cv.detector import detect  # noqa: E402

SEVEN_ZIP = os.getenv("SEVEN_ZIP", r"C:\Program Files\7-Zip\7z.exe")
TMP = os.path.join("research_local", "tmp")
FIELDS = ["bundle", "file", "weight_g_inferred", "img_w", "img_h", "n_boxes", "conf", "box_w_px",
          "box_h_px", "box_area_frac", "touches_edge", "sharpness"]


def photos_of(root: str, name: str):
    """Yield (path, bundle) for one archive (extracted then removed by the caller) or loose folder."""
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP, exist_ok=True)
    subprocess.run([SEVEN_ZIP, "x", os.path.join(root, name), f"-o{TMP}", "-y", "-bso0", "-bsp0"], check=True)
    for dirpath, _, files in os.walk(TMP):
        for f in sorted(files):
            if f.lower().endswith(".jpg"):
                yield os.path.join(dirpath, f)


def measure(path: str, params):
    data = np.fromfile(path, dtype=np.uint8)                  # np.fromfile: non-ASCII file names
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        return None
    h, w = image.shape[:2]
    scale = 1280 / max(h, w)
    small = cv2.resize(image, (round(w * scale), round(h * scale))) if scale < 1 else image
    sharp = float(cv2.Laplacian(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
    boxes = detect(small, params)
    row = {"img_w": w, "img_h": h, "n_boxes": len(boxes), "sharpness": round(sharp, 1)}
    if boxes:
        b = boxes[0]
        bw, bh = (b["x2"] - b["x1"]) / scale, (b["y2"] - b["y1"]) / scale
        sh, sw = small.shape[:2]
        row.update(conf=round(b["confidence"], 3), box_w_px=round(bw), box_h_px=round(bh),
                   box_area_frac=round(bw * bh / (w * h), 4),
                   touches_edge=int(b["x1"] < 3 or b["y1"] < 3 or b["x2"] > sw - 3 or b["y2"] > sh - 3))
    return row


def main() -> int:
    root = sys.argv[1]
    params = load_params()
    os.makedirs("research_local", exist_ok=True)
    out = open("research_local/cobb_detections.csv", "w", newline="", encoding="utf-8")
    writer = csv.DictWriter(out, fieldnames=FIELDS)
    writer.writeheader()
    started, done = time.time(), 0
    work = [n for n in sorted(os.listdir(root)) if n.lower().endswith(".rar")]
    for name in work:
        bundle = name[:-4]
        m = re.match(r"\d+", bundle)
        for path in photos_of(root, name):
            row = measure(path, params)
            if row is None:
                continue
            writer.writerow({"bundle": bundle, "file": os.path.basename(path), "weight_g_inferred": m.group() if m else "", **row})
            done += 1
        out.flush()
        print(f"{bundle}: total photos so far {done} ({time.time() - started:.0f}s)", flush=True)
    for folder in ("547", "562"):                              # already unpacked in the download
        path = os.path.join(root, folder)
        if os.path.isdir(path):
            for f in sorted(os.listdir(path)):
                row = measure(os.path.join(path, f), params)
                if row:
                    writer.writerow({"bundle": folder, "file": f, "weight_g_inferred": folder, **row})
    out.close()
    shutil.rmtree(TMP, ignore_errors=True)
    print("finished", done, "photos from archives")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
