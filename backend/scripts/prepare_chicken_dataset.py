"""Inventory the real chicken-on-scale photos and (re)build manifest.json + labels.csv.

    python scripts/prepare_chicken_dataset.py [--raw dataset] [--out datasets/chicken_weight]

Read-only on the raw photos. Safe to re-run: sample ids come from file checksums and existing label values are kept.
Output lives under datasets/ (git-ignored: private client photos and everything derived from them).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import research_dataset as rd  # noqa: E402

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def default_raw() -> str:
    for candidate in ("datasets/chicken_weight/raw", "dataset"):
        if os.path.isdir(os.path.join(BACKEND, candidate)):
            return os.path.join(BACKEND, candidate)
    return os.path.join(BACKEND, "datasets", "chicken_weight", "raw")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default=default_raw())
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight"))
    args = ap.parse_args(argv)
    try:
        entries = rd.discover(args.raw)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        return 2
    for sub in ("processed/chicken_masks", "processed/chicken_crops", "processed/scale_crops", "processed/depth_maps",
                "features", "validation", "results"):
        os.makedirs(os.path.join(args.out, sub), exist_ok=True)
    manifest = rd.write_manifest(os.path.join(args.out, "manifest.json"), args.raw, entries)
    labels_path = os.path.join(args.out, "labels.csv")
    rd.save_labels(labels_path, rd.merge_labels(rd.load_labels(labels_path), rd.unique(entries) +
                                                [e for e in entries if e["duplicate_of"] or not e["decodable"]]))
    print(f"files={manifest['total_files']} unique_images={manifest['unique_images']} "
          f"exact_duplicates={manifest['exact_duplicates']} unreadable={manifest['unreadable']}")
    for e in entries:
        flag = f"  [{e['exclusion_reason']}]" if e["exclusion_reason"] else ""
        print(f"  {e['sample_id']}  {e['width']}x{e['height']}  sharp={e['sharpness']}  bright={e['brightness']}{flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
