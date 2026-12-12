"""Research dataset handling for the real chicken-on-scale photos (offline tooling, never used by scan requests).

* Raw photos are only ever READ. Nothing here resizes, rewrites or renames them.
* Every sample gets a stable id from the SHA-256 of its bytes, so re-running never duplicates records.
* Exact duplicate files are detected by checksum. Visual similarity is NOT used to claim two photos show the same
  chicken, so ``chicken_id`` stays unknown (and every photo is its own group) unless a human supplies it.
* labels.csv is merge-preserving: values a person (or an earlier run) wrote are kept, new samples are appended.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone

import cv2
import numpy as np

IMAGE_EXTS = {".jpg", ".jpeg", ".jfif", ".png", ".webp"}      # .jfif is ordinary JPEG
LABEL_COLUMNS = [
    "sample_id", "filename", "checksum_sha256", "chicken_id", "actual_kg", "weight_unit", "unit_price", "total_price",
    "label_method", "label_status", "interference", "camera_angle", "camera_angle_source", "body_visibility",
    "image_quality", "calibration", "processing_status", "exclusion_reason",
]
# Statuses. Only these may be used to FIT or EVALUATE a model.
USABLE_LABEL_STATUSES = {"VERIFIED"}
LABEL_STATUSES = {"VERIFIED", "PENDING_REVIEW", "AMBIGUOUS", "UNREADABLE", "POTENTIAL_INTERFERENCE"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode(data: bytes) -> np.ndarray | None:
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is not None:
        return img
    try:                                            # WebP/odd containers OpenCV build cannot decode
        from PIL import Image
        import io
        return cv2.cvtColor(np.array(Image.open(io.BytesIO(data)).convert("RGB")), cv2.COLOR_RGB2BGR)
    except Exception:  # noqa: BLE001
        return None


def discover(raw_dir: str) -> list[dict]:
    """Inventory of every supported image under ``raw_dir`` (non-recursive is wrong for nested folders: recursive)."""
    if not os.path.isdir(raw_dir):
        raise FileNotFoundError(f"dataset directory not found: {raw_dir}")
    entries, first_by_hash = [], {}
    for root, _dirs, files in os.walk(raw_dir):
        for name in sorted(files):
            path = os.path.join(root, name)
            ext = os.path.splitext(name)[1].lower()
            if ext not in IMAGE_EXTS:
                continue
            with open(path, "rb") as fh:
                data = fh.read()
            digest = sha256_bytes(data)
            img = decode(data)
            entry = {"sample_id": "cw-" + digest[:10], "filename": os.path.relpath(path, raw_dir).replace("\\", "/"),
                     "checksum_sha256": digest, "bytes": len(data), "decodable": img is not None,
                     "width": None, "height": None, "sharpness": None, "brightness": None,
                     "duplicate_of": None, "exclusion_reason": None}
            if img is None:
                entry["exclusion_reason"] = "UNREADABLE_IMAGE"
            else:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                small = cv2.resize(gray, (640, int(640 * gray.shape[0] / gray.shape[1]))) if gray.shape[1] > 640 else gray
                entry.update(width=int(img.shape[1]), height=int(img.shape[0]),
                             sharpness=round(float(cv2.Laplacian(small, cv2.CV_64F).var()), 1),
                             brightness=round(float(gray.mean()), 1))
            if digest in first_by_hash:
                entry["duplicate_of"] = first_by_hash[digest]
                entry["exclusion_reason"] = f"EXACT_DUPLICATE_OF:{first_by_hash[digest]}"
            else:
                first_by_hash[digest] = entry["sample_id"]
            entries.append(entry)
    return sorted(entries, key=lambda e: e["filename"])


def unique(entries: list[dict]) -> list[dict]:
    """One entry per distinct image (duplicates and unreadable files removed)."""
    return [e for e in entries if e["duplicate_of"] is None and e["decodable"]]


def write_manifest(path: str, raw_dir: str, entries: list[dict]) -> dict:
    manifest = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "raw_dir": os.path.basename(os.path.normpath(raw_dir)),     # never an absolute private path
                "total_files": len(entries), "unique_images": len(unique(entries)),
                "exact_duplicates": sum(e["duplicate_of"] is not None for e in entries),
                "unreadable": sum(not e["decodable"] for e in entries), "samples": entries}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    return manifest


def load_labels(path: str) -> dict[str, dict]:
    if not os.path.isfile(path):
        return {}
    with open(path, newline="", encoding="utf-8") as fh:
        return {row["sample_id"]: row for row in csv.DictReader(fh) if row.get("sample_id")}


def merge_labels(existing: dict[str, dict], entries: list[dict]) -> dict[str, dict]:
    """Keep every existing value; add rows for new samples. Never overwrites what is already recorded."""
    merged = {k: {c: v.get(c, "") for c in LABEL_COLUMNS} for k, v in existing.items()}
    for e in entries:
        row = merged.setdefault(e["sample_id"], {c: "" for c in LABEL_COLUMNS})
        for key, value in (("sample_id", e["sample_id"]), ("filename", e["filename"]),
                           ("checksum_sha256", e["checksum_sha256"])):
            row[key] = value
        if not row["label_status"]:
            row["label_status"] = "PENDING_REVIEW"
        if not row["processing_status"]:
            row["processing_status"] = "DISCOVERED"
        if e["exclusion_reason"] and not row["exclusion_reason"]:
            row["exclusion_reason"] = e["exclusion_reason"]
    return merged


def save_labels(path: str, rows: dict[str, dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=LABEL_COLUMNS)
        writer.writeheader()
        for key in sorted(rows):
            writer.writerow({c: rows[key].get(c, "") for c in LABEL_COLUMNS})


def price_consistency(weight_kg: float | None, unit_price: float | None, total_price: float | None,
                      weight_step_kg: float = 0.002, price_step: float = 0.01) -> dict:
    """Secondary arithmetic check: total = weight x unit price, allowing for display rounding.

    A zero or missing price is "not applicable", never a failure. Agreement is NOT proof the scale was tared or
    calibrated; disagreement means a digit or the decimal point was probably misread and the reading needs review.
    """
    if weight_kg is None or not unit_price or not total_price:
        return {"applicable": False, "consistent": None, "expected_total": None}
    expected = weight_kg * unit_price
    tolerance = (weight_step_kg / 2) * unit_price + price_step / 2 + 1e-9
    return {"applicable": True, "consistent": abs(expected - total_price) <= tolerance,
            "expected_total": round(expected, 3), "tolerance": round(tolerance, 3)}


def to_float(text) -> float | None:
    try:
        value = float(str(text).replace(",", ".").strip())
    except (TypeError, ValueError):
        return None
    return value if np.isfinite(value) else None


def label_kg(text, unit) -> float | None:
    """Displayed weight text + unit -> kilograms (None if unreadable or unit unknown)."""
    value = to_float(text)
    factor = {"kg": 1.0, "g": 0.001, "lb": 0.45359237, "oz": 0.028349523125}.get(str(unit or "").lower())
    return None if value is None or factor is None else round(value * factor, 4)
