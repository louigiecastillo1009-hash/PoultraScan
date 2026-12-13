"""Build the verified weight-label manifest for the Kaggle "Inferring Broiler Chicken Weight" videos.

    python scripts/build_weight_manifest.py [--root dataset/Dataset] [--out datasets/chicken_weight/manifests]

Evidence the manifest is built from (and nothing else):
  * Video FILENAMES such as ``2.385Kg(1).mp4`` - the researchers' weight label, kilograms, 3 decimals.
  * The researchers' own TakePictures.ipynb, which lists the same 45 names explicitly (read as text, never run).
Each label is therefore traceable and cross-checked, but it is NOT independently verifiable here: the files do not
document how or when the bird was weighed. The manifest says so (label_verification) instead of upgrading the claim.

Identity: the dataset has no chicken IDs. Videos that share a weight label (2.385, 2.445, 2.460, 2.600, 2.705 kg) may
be the same bird filmed again, so they share one ``group_id`` and are never split across train and test. That makes
the independent-chicken count a RANGE: groups (lower bound) .. labelled videos (upper bound).

Excluded on purpose (with reasons): Video1.mp4 (no weight) and every Pictures/*.jpg (frames of these videos cut for
segmentation training; the picture -> video mapping is not recorded and the files carry no weight).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys

import cv2

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = re.compile(r"^(?P<kg>\d\.\d{3})Kg(?:\((?P<dup>\d+)\))?\.mp4$")
COLUMNS = ["sample_id", "video_id", "group_id", "source_path", "original_filename", "weight_original", "weight_unit",
           "actual_kg", "label_source", "label_verification", "notebook_list_match", "camera_angle", "camera_angle_status",
           "calibration", "width", "height", "fps", "frames", "duration_s", "dataset_version", "training_eligibility",
           "exclusion_reason"]


def notebook_labels(root: str) -> set[str]:
    """Names listed in the researchers' notebook (source text only)."""
    path = os.path.join(root, "Algorithms", "TakePictures.ipynb")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        src = "\n".join("".join(c.get("source", [])) for c in json.load(fh)["cells"])
    return set(re.findall(r'"(\d\.\d{3}Kg(?:\(\d+\))?)"', src))


def build(root: str) -> list[dict]:
    vdir = os.path.join(root, "Videos")
    listed = notebook_labels(root)
    rows = []
    for f in sorted(os.listdir(vdir)):
        if not f.lower().endswith(".mp4"):
            continue
        cap = cv2.VideoCapture(os.path.join(vdir, f))
        fps, n = cap.get(cv2.CAP_PROP_FPS), cap.get(cv2.CAP_PROP_FRAME_COUNT)
        meta = dict(width=int(cap.get(3)), height=int(cap.get(4)), fps=round(fps, 2), frames=int(n),
                    duration_s=round(n / fps, 2) if fps else "")
        readable = cap.isOpened()
        cap.release()
        vid = re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(f)[0]).strip("_").lower()
        m = NAME.match(f)
        row = {"sample_id": f"kg-{vid}", "video_id": vid, "source_path": f"Videos/{f}", "original_filename": f,
               "weight_unit": "kg", "label_source": "video_filename", "camera_angle": "top_view",
               "camera_angle_status": "inferred_from_sampled_frames_only", "calibration": "none (no marker; camera height unknown)",
               "dataset_version": "kaggle-lucasheilbuthh-v2", **meta}
        if not readable:
            row.update(training_eligibility="EXCLUDED", exclusion_reason="video_unreadable")
        elif not m:
            row.update(group_id=f"nolabel-{vid}", weight_original="", actual_kg="", label_verification="none",
                       notebook_list_match=False, training_eligibility="EXCLUDED", exclusion_reason="no_weight_label_in_filename")
        else:
            stem = f[:-4]
            kg = float(m.group("kg"))
            row.update(group_id=f"w{m.group('kg')}", weight_original=f"{m.group('kg')}Kg", actual_kg=kg,
                       notebook_list_match=stem in listed,
                       label_verification=("filename+researcher_notebook_list" if stem in listed else "filename_only"),
                       training_eligibility="ELIGIBLE", exclusion_reason="")
        rows.append(row)
    return rows


def summary(rows: list[dict], root: str) -> dict:
    elig = [r for r in rows if r["training_eligibility"] == "ELIGIBLE"]
    groups = {r["group_id"] for r in elig}
    n_pics = sum(1 for _, _, fs in os.walk(os.path.join(root, "Pictures")) for f in fs if f.lower().endswith(".jpg"))
    return {
        "labelled_videos": len(elig), "independent_chickens_lower_bound": len(groups),
        "independent_chickens_upper_bound": len(elig),
        "repeated_weight_groups": {g: [r["original_filename"] for r in elig if r["group_id"] == g]
                                   for g in sorted(groups) if sum(r["group_id"] == g for r in elig) > 1},
        "weight_range_kg": [min(r["actual_kg"] for r in elig), max(r["actual_kg"] for r in elig)],
        "excluded_videos": [{"file": r["original_filename"], "reason": r["exclusion_reason"]} for r in rows
                            if r["training_eligibility"] != "ELIGIBLE"],
        "excluded_pictures": {"count": n_pics, "reason": "no weight label; picture->video mapping not recorded; "
                                                         "interleaved train/val/test split of neighbouring frames"},
        "label_verification": {"filename+researcher_notebook_list": sum(r["label_verification"] == "filename+researcher_notebook_list" for r in elig),
                               "filename_only": sum(r["label_verification"] == "filename_only" for r in elig)},
        "caveat": "Weights are the researchers' labels taken from filenames; how they were measured is not documented in the files.",
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.path.join(BACKEND, "dataset", "Dataset"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight", "manifests"))
    args = ap.parse_args(argv)
    if not os.path.isdir(os.path.join(args.root, "Videos")):
        print(f"no Videos directory under {args.root}", file=sys.stderr)
        return 2
    rows = build(args.root)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "kaggle_video_manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)
    s = summary(rows, args.root)
    with open(os.path.join(args.out, "kaggle_manifest_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=2)
    print(json.dumps({k: s[k] for k in ("labelled_videos", "independent_chickens_lower_bound",
                                       "independent_chickens_upper_bound", "weight_range_kg", "label_verification")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
