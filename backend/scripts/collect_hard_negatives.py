"""Collect HARD NEGATIVES (things the detector boxes as chickens that are not) for FUTURE training. Collection only:
no training happens here and nothing is downloaded.

Workflow
  1. `collect`   run the production detector over AUTHORISED photos. Every confident box is cropped into
                 <out>/crops/ and listed in <out>/manifest.csv with an empty `review_label`. Optional --audit files
                 (the object_validation diagnostics stored with scan photos) add the validator's suggestion in the
                 `suggested` column. A suggestion is NEVER a label.
  2. a person fills `review_label` with chicken | not_chicken | unsure (and `category`, e.g. blue_container, stand,
     feeder, bucket, shoe, bag, other_animal). When a photo contains both chickens and objects, every real chicken
     must be labelled `chicken`: never background.
  3. `finalize`  writes labels.csv containing ONLY human-labelled rows, with `split` = dev or test. The split is a
     function of the PHOTO's hash, so crops of one photo can never straddle dev and test, and the independent test set
     stays untouched by tuning.

Usage (from backend/):
    python scripts/collect_hard_negatives.py collect --images DIR --out research_local/hard_negatives [--audit a.json ...]
    python scripts/collect_hard_negatives.py finalize --out research_local/hard_negatives
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

FIELDS = ["crop", "photo", "photo_sha256", "box_x1", "box_y1", "box_x2", "box_y2", "detector_confidence",
          "suggested", "suggested_source", "review_label", "category", "reviewer", "split"]
LABELS = {"chicken", "not_chicken", "unsure"}
TEST_SHARE = 20            # percent of PHOTOS reserved as the independent test set


def split_for(photo_sha256: str) -> str:
    """Deterministic, by photo: the same photo always lands in the same split."""
    return "test" if int(photo_sha256[:8], 16) % 100 < TEST_SHARE else "dev"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def finalize_rows(rows: list[dict]) -> list[dict]:
    """Only rows a person labelled. Suggestions, blanks and unknown labels are excluded."""
    out = []
    for r in rows:
        label = (r.get("review_label") or "").strip().lower()
        if label in LABELS and (r.get("reviewer") or "").strip():
            out.append({**r, "review_label": label, "split": split_for(r["photo_sha256"])})
    return out


def suggestions_from_audits(paths: list[str]) -> dict[tuple[str, int, int], tuple[str, str]]:
    """{(photo, round(x1), round(y1)): (suggested_label, source)} from stored object_validation diagnostics."""
    found = {}
    for path in paths:
        audit = json.load(open(path, encoding="utf-8"))
        photo = audit.get("photo") or os.path.basename(path)
        for c in (audit.get("object_validation") or audit).get("candidates", []):
            box = c.get("box") or {}
            if {"x1", "y1"} <= set(box):
                found[(photo, round(box["x1"]), round(box["y1"]))] = (c["state"], c.get("source", ""))
    return found


def collect(images: str, out: str, audits: list[str], min_conf: float) -> int:
    import cv2
    from scan_cv.config import load_params
    from scan_cv.detector import detect
    import dataclasses
    params = dataclasses.replace(load_params(), min_confidence=min_conf)
    suggested = suggestions_from_audits(audits)
    os.makedirs(os.path.join(out, "crops"), exist_ok=True)
    manifest = os.path.join(out, "manifest.csv")
    existing = list(csv.DictReader(open(manifest, encoding="utf-8"))) if os.path.exists(manifest) else []
    seen = {r["crop"] for r in existing}
    rows = list(existing)
    for name in sorted(os.listdir(images)):
        path = os.path.join(images, name)
        image = cv2.imread(path)
        if image is None:
            continue
        digest = sha256_file(path)
        for i, b in enumerate(detect(image, params), start=1):
            crop_name = f"{digest[:12]}_{i}.jpg"
            if crop_name in seen:
                continue
            x1, y1, x2, y2 = (int(max(0, b[k])) for k in ("x1", "y1", "x2", "y2"))
            cv2.imwrite(os.path.join(out, "crops", crop_name), image[y1:y2, x1:x2])
            hint = suggested.get((name, x1, y1), ("", ""))
            rows.append({"crop": crop_name, "photo": name, "photo_sha256": digest, "box_x1": x1, "box_y1": y1, "box_x2": x2,
                         "box_y2": y2, "detector_confidence": round(b["confidence"], 3), "suggested": hint[0],
                         "suggested_source": hint[1], "review_label": "", "category": "", "reviewer": "", "split": ""})
    with open(manifest, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--images", required=True)
    c.add_argument("--out", required=True)
    c.add_argument("--audit", nargs="*", default=[])
    c.add_argument("--min-conf", type=float, default=0.5)
    f = sub.add_parser("finalize")
    f.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "collect":
        print(f"{collect(args.images, args.out, args.audit, args.min_conf)} candidate crops in {args.out}/manifest.csv (unlabelled)")
        return
    rows = list(csv.DictReader(open(os.path.join(args.out, "manifest.csv"), encoding="utf-8")))
    final = finalize_rows(rows)
    with open(os.path.join(args.out, "labels.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(final)
    print(f"{len(final)} human-labelled rows of {len(rows)} -> labels.csv "
          f"({sum(r['split'] == 'test' for r in final)} in the independent test split)")


if __name__ == "__main__":
    main()
