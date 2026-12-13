"""Read-only inventory of an extracted external chicken-weight dataset (default: the Kaggle "Inferring Broiler
Chicken Weight" extraction). Nothing in the dataset is modified, renamed, executed or loaded as a model.

    python scripts/audit_weight_dataset.py [--root dataset/Dataset] [--out datasets/chicken_weight/manifests]

Streams the directory (one file at a time; images are only header-probed, videos only metadata-probed), hashes
files for duplicate detection, summarises JSON annotations and notebooks as DATA, and lists model artifacts by
format. Third-party serialized models (.pth/.pkl/.joblib) are never deserialised. Writes kaggle_audit.json.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys

import cv2

BACKEND = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNSAFE_EXT = {".pth", ".pt", ".pkl", ".pickle", ".joblib", ".h5", ".ckpt"}
LICENSE_NAMES = ("license", "licence", "copying", "readme")


def sha256(path: str, block: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(block), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_image(path: str):
    try:
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            return {"ok": True, "w": im.width, "h": im.height}
    except Exception as exc:  # noqa: BLE001 - corrupted or unreadable is a finding, not a crash
        return {"ok": False, "error": type(exc).__name__}


def probe_video(path: str):
    cap = cv2.VideoCapture(path)
    try:
        if not cap.isOpened():
            return {"ok": False, "error": "cannot_open"}
        n, fps = cap.get(cv2.CAP_PROP_FRAME_COUNT), cap.get(cv2.CAP_PROP_FPS)
        ok, _ = cap.read()
        return {"ok": bool(ok), "w": int(cap.get(3)), "h": int(cap.get(4)), "fps": round(fps, 2), "frames": int(n),
                "duration_s": round(n / fps, 2) if fps else None}
    finally:
        cap.release()


def summarize_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError:                                           # JSON Lines (e.g. Detectron2 metrics.json) or damaged
        try:
            with open(path, encoding="utf-8") as fh:
                lines = [json.loads(x) for x in fh if x.strip()]
            return {"format": "json_lines", "records": len(lines), "keys": sorted(lines[0])[:12] if lines else [],
                    "has_weight_field": False}
        except ValueError:
            return {"format": "unparseable_json", "has_weight_field": False}
    if isinstance(data, list):
        return {"format": "json_list", "records": len(data), "has_weight_field": False}
    if isinstance(data, dict) and "annotations" in data:      # COCO: segmentation labels, NOT weights
        keys = set()
        for a in data["annotations"][:50]:
            keys |= set(a)
        return {"format": "coco_instance_segmentation", "images": len(data.get("images", [])),
                "annotations": len(data["annotations"]), "annotation_keys": sorted(keys),
                "categories": sorted({c.get("name") for c in data.get("categories", [])}),
                "has_weight_field": any(re.search(r"weight|peso|kg", k, re.I) for k in keys)}
    if isinstance(data, dict):                                  # VIA/VGG regions export
        sample = next(iter(data.values()), {})
        attrs = set()
        for v in list(data.values())[:50]:
            for r in (v.get("regions") or {}).values() if isinstance(v.get("regions"), dict) else v.get("regions", []):
                attrs |= set((r.get("region_attributes") or {}))
        return {"format": "via_regions", "entries": len(data), "entry_keys": sorted(sample)[:12],
                "region_attributes": sorted(attrs), "has_weight_field": any(re.search(r"weight|peso|kg", a, re.I) for a in attrs)}
    return {"format": type(data).__name__}


def summarize_notebook(path: str) -> dict:
    """Source cells only; outputs are ignored and nothing is executed."""
    with open(path, encoding="utf-8") as fh:
        nb = json.load(fh)
    src = "\n".join("".join(c.get("source", [])) for c in nb.get("cells", []) if c.get("cell_type") == "code")
    libs = sorted(set(re.findall(r"^\s*(?:import|from)\s+([A-Za-z0-9_]+)", src, re.M)))
    return {"cells": len(nb.get("cells", [])), "imports": libs, "reads_drive_paths": sorted(set(re.findall(r"/content/drive[^\"' )]+", src)))[:8],
            "size_bytes": os.path.getsize(path)}


def audit(root: str) -> dict:
    root = os.path.abspath(root)
    by_ext, by_dir = collections.Counter(), collections.defaultdict(lambda: {"files": 0, "bytes": 0})
    hashes, images, videos, jsons, nbs, models, corrupt, license_files, tabular = (
        collections.defaultdict(list), [], [], {}, {}, [], [], [], [])
    total = size = 0
    for dirpath, _, files in os.walk(root):
        for f in files:
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root).replace("\\", "/")
            ext, nbytes = os.path.splitext(f)[1].lower(), os.path.getsize(p)
            total, size = total + 1, size + nbytes
            by_ext[ext] += 1
            top = rel.split("/")[0]
            by_dir[top]["files"] += 1
            by_dir[top]["bytes"] += nbytes
            if ext in (".jpg", ".jpeg", ".png", ".jfif", ".bmp"):
                r = probe_image(p)
                images.append(r)
                if not r["ok"]:
                    corrupt.append(rel)
                if nbytes < 50_000_000:
                    hashes[sha256(p)].append(rel)
            elif ext in (".mp4", ".avi", ".mov", ".mkv"):
                r = probe_video(p)
                videos.append({"file": rel, **r})
                if not r["ok"]:
                    corrupt.append(rel)
                hashes[sha256(p)].append(rel)
            elif ext == ".json":
                jsons[rel] = summarize_json(p)
            elif ext == ".ipynb":
                nbs[rel] = summarize_notebook(p)
            elif ext in (".csv", ".xlsx", ".xls", ".tsv"):
                tabular.append(rel)
            if ext in UNSAFE_EXT or any(rel.endswith(s) for s in ("saved_model.pb",)) or ext in (".onnx", ".pb", ".pth"):
                models.append({"file": rel, "bytes": nbytes, "format": ext or "pb",
                               "loaded": False, "unsafe_to_deserialise": ext in UNSAFE_EXT})
            if any(n in f.lower() for n in LICENSE_NAMES):
                license_files.append(rel)
    dup = {h: v for h, v in hashes.items() if len(v) > 1}
    res = collections.Counter((i.get("w"), i.get("h")) for i in images if i["ok"])
    vres = collections.Counter((v.get("w"), v.get("h"), v.get("fps")) for v in videos if v["ok"])
    return {
        "root": root, "total_files": total, "total_bytes": size, "files_by_extension": dict(by_ext),
        "top_level": dict(by_dir), "images": {"count": len(images), "resolutions": {f"{k[0]}x{k[1]}": v for k, v in res.items()}},
        "videos": {"count": len(videos), "resolution_fps": {f"{k[0]}x{k[1]}@{k[2]}": v for k, v in vres.items()},
                   "total_frames": sum(v.get("frames", 0) for v in videos),
                   "total_seconds": round(sum(v.get("duration_s") or 0 for v in videos), 1), "items": videos},
        "json_files": jsons, "notebooks": nbs, "tabular_files": tabular, "model_artifacts": models,
        "exact_duplicate_groups": list(dup.values()), "corrupted_or_unreadable": corrupt,
        "license_files_found": license_files,
        "license_note": ("No license file is included in the extracted data. The Kaggle page states "
                         "CDLA-Permissive-1.0; that is not verified from the files themselves."
                         if not license_files else "see license_files_found"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.path.join(BACKEND, "dataset", "Dataset"))
    ap.add_argument("--out", default=os.path.join(BACKEND, "datasets", "chicken_weight", "manifests"))
    args = ap.parse_args(argv)
    if not os.path.isdir(args.root):
        print(f"dataset root not found: {args.root}", file=sys.stderr)
        return 2
    report = audit(args.root)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "kaggle_audit.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"files={report['total_files']} images={report['images']['count']} videos={report['videos']['count']} "
          f"json={len(report['json_files'])} notebooks={len(report['notebooks'])} models={len(report['model_artifacts'])} "
          f"dup_groups={len(report['exact_duplicate_groups'])} corrupt={len(report['corrupted_or_unreadable'])}")
    print("wrote", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
