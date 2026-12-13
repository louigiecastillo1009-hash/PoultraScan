"""Bounded, resumable, quality-aware frame extraction from the labelled Kaggle videos.

    python scripts/extract_video_frames.py [--per-video 8] [--candidates 24] [--out datasets/chicken_weight]

For each ELIGIBLE video in the manifest: sample ``--candidates`` frames evenly across the clip (never every frame),
score each by sharpness (variance of the Laplacian), keep the ``--per-video`` sharpest that are at least
``--min-gap`` frames apart, and save them as JPEG under processed/kaggle_frames/<video_id>/. Every kept frame keeps its
video_id, frame number, timestamp and group_id in frames_index.csv, so no frame can be treated as an independent bird.
Existing frames are not re-extracted (resumable); one video at a time keeps memory flat. Videos are never modified.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys

import cv2
import numpy as np

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_COLUMNS = ["frame_id", "video_id", "group_id", "actual_kg", "frame_number", "timestamp_s", "sharpness",
                 "brightness", "path", "fps"]


def sharpness(img) -> float:
    return float(cv2.Laplacian(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())


def pick_frames(cap, n_frames: int, candidates: int, keep: int, min_gap: int):
    """Evenly spaced candidates (10%-90% of the clip, avoiding start/end shake) -> the sharpest, well separated ones."""
    if n_frames <= 0:
        return []
    lo, hi = int(n_frames * 0.1), max(int(n_frames * 0.9) - 1, int(n_frames * 0.1))
    idx = sorted({int(round(v)) for v in np.linspace(lo, hi, min(candidates, max(hi - lo + 1, 1)))})
    scored = []
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, fr = cap.read()
        if ok and fr is not None:
            scored.append((sharpness(fr), i, fr))
    scored.sort(key=lambda t: -t[0])
    chosen = []
    for s, i, fr in scored:
        if all(abs(i - j) >= min_gap for _, j, _ in chosen):
            chosen.append((s, i, fr))
        if len(chosen) >= keep:
            break
    return sorted(chosen, key=lambda t: t[1])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.path.join(BACKEND, "dataset", "Dataset"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    ap.add_argument("--per-video", type=int, default=8)
    ap.add_argument("--candidates", type=int, default=24)
    ap.add_argument("--min-gap", type=int, default=3)
    args = ap.parse_args(argv)
    manifest = os.path.join(args.out, "manifests", "kaggle_video_manifest.csv")
    if not os.path.exists(manifest):
        print("run scripts/build_weight_manifest.py first", file=sys.stderr)
        return 2
    index_path = os.path.join(args.out, "manifests", "kaggle_frames_index.csv")
    done = {}
    if os.path.exists(index_path):
        with open(index_path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                done.setdefault(r["video_id"], []).append(r)
    rows = []
    with open(manifest, newline="", encoding="utf-8") as fh:
        videos = [r for r in csv.DictReader(fh) if r["training_eligibility"] == "ELIGIBLE"]
    for v in videos:
        vid = v["video_id"]
        existing = [r for r in done.get(vid, []) if os.path.exists(r["path"])]
        if len(existing) >= 1:                                   # resumable: unchanged videos are skipped
            rows += existing
            continue
        cap = cv2.VideoCapture(os.path.join(args.root, v["source_path"]))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        folder = os.path.join(args.out, "processed", "kaggle_frames", vid)
        os.makedirs(folder, exist_ok=True)
        for s, i, fr in pick_frames(cap, n, args.candidates, args.per_video, args.min_gap):
            path = os.path.join(folder, f"f{i:06d}.jpg")
            cv2.imwrite(path, fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
            rows.append({"frame_id": f"{vid}-f{i:06d}", "video_id": vid, "group_id": v["group_id"],
                         "actual_kg": v["actual_kg"], "frame_number": i, "timestamp_s": round(i / fps, 3),
                         "sharpness": round(s, 2), "brightness": round(float(fr.mean()), 1), "path": path, "fps": round(fps, 2)})
        cap.release()
        print(vid, sum(1 for r in rows if r["video_id"] == vid), "frames", flush=True)
    with open(index_path, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=INDEX_COLUMNS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)
    print(f"{len(rows)} frames from {len({r['video_id'] for r in rows})} videos -> {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
