"""Research measurement export / import (CSV) for building the weight and oil regression datasets.

Nothing here invents a value: export copies what the scanner and the researcher recorded, and
import validates the researcher's own measurements before storing them on existing scans.
"""
from __future__ import annotations

import csv
import io
import json
import math

from models.ai_prediction import AIPrediction
from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.scan_session import ScanSession
from services.oil_estimator import OilMeasurementError, measured_yield_or_none

EXPORT_COLUMNS = [
    "detected_chicken_id", "chicken_id", "scan_id", "scan_photo_id", "breed", "age_days",
    "camera_distance_cm", "calibration_method", "body_length_cm", "body_width_cm",
    "scan_method", "weight_context", "actual_weight_kg", "ai_visual_weight_kg", "regression_weight_kg", "initial_fat_g",
    "extracted_oil_g", "oil_yield_percent", "measured_date", "notes",
]
# Plausibility bounds. A value outside them is almost always a unit mistake (g typed as kg).
MAX_WEIGHT_KG = 15.0
MAX_FAT_G = 3000.0


class RowError(ValueError):
    pass


def _num(row, key, *, positive=False, maximum=None):
    raw = row.get(key)
    if isinstance(raw, str):
        raw = raw.strip()
    if raw in (None, ""):
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise RowError(f"{key} is not a number")
    if not math.isfinite(value) or value < 0 or (positive and value == 0):
        raise RowError(f"{key} must be a positive number")
    if maximum is not None and value > maximum:
        raise RowError(f"{key}={value:g} is implausibly large; check the unit")
    return value


def parse_row(row: dict) -> dict:
    """Validate one CSV row and return the fields to store (only those supplied)."""
    out = {}
    weight = _num(row, "actual_weight_kg", positive=True, maximum=MAX_WEIGHT_KG)
    fat = _num(row, "initial_fat_g", positive=True, maximum=MAX_FAT_G)
    oil = _num(row, "extracted_oil_g", maximum=MAX_FAT_G)
    distance = _num(row, "camera_distance_cm", positive=True, maximum=5000)
    if weight is not None:
        out["measured_weight_kg"] = weight
    if fat is not None:
        out["measured_fat_weight_g"] = fat
    if oil is not None:
        out["measured_oil_weight_g"] = oil
    if distance is not None:
        out["camera_distance_cm"] = distance
    try:
        measured_yield_or_none(oil, fat)    # rejects oil > fat and other impossible pairs
    except OilMeasurementError as error:
        raise RowError(str(error))
    age = _num(row, "age_days", maximum=3650)
    if age is not None:
        out["age_days"] = int(age)
    for csv_key, field, limit in (("chicken_id", "bird_tag", 64), ("breed", "breed", 64),
                                  ("notes", "research_notes", 500)):
        text = (row.get(csv_key) or "").strip()
        if text:
            out[field] = text[:limit]
    return out


def _owned_chickens(db, user_id):
    return (db.query(DetectedChicken)
            .join(ScanSession, ScanSession.id == DetectedChicken.scan_session_id)
            .join(Farm, Farm.id == ScanSession.farm_id)
            .filter(Farm.user_id == user_id))


def _scan_info(prediction) -> dict:
    """How the stored estimate was produced (quick/enhanced, with or without outline features)."""
    try:
        return (json.loads(prediction.health_screening).get("scan_info") or {}) if prediction is not None             and prediction.health_screening else {}
    except (TypeError, ValueError, AttributeError):
        return {}


def export_rows(db, user_id) -> list[dict]:
    rows = []
    for chicken in _owned_chickens(db, user_id).order_by(DetectedChicken.id).all():
        prediction = (db.query(AIPrediction).filter(AIPrediction.detected_chicken_id == chicken.id)
                      .order_by(AIPrediction.id.desc()).first())
        fat, oil = chicken.measured_fat_weight_g, chicken.measured_oil_weight_g
        info = _scan_info(prediction)
        rows.append({
            "scan_method": info.get("scan_method"), "weight_context": info.get("weight_context"),
            "detected_chicken_id": chicken.id,
            "chicken_id": chicken.bird_tag or f"det{chicken.id}",
            "scan_id": chicken.scan_session_id, "scan_photo_id": chicken.scan_photo_id,
            "breed": chicken.breed, "age_days": chicken.age_days,
            "camera_distance_cm": chicken.camera_distance_cm,
            "calibration_method": "marker" if chicken.scale_px_per_cm else "none",
            "body_length_cm": chicken.body_length_cm, "body_width_cm": chicken.body_width_cm,
            "actual_weight_kg": float(chicken.measured_weight_kg) if chicken.measured_weight_kg is not None else None,
            "ai_visual_weight_kg": (float(prediction.estimated_weight)
                                    if prediction is not None and prediction.estimated_weight else None),
            "regression_weight_kg": (float(chicken.calibrated_weight_kg)
                                     if chicken.calibrated_weight_kg is not None else None),
            "initial_fat_g": float(fat) if fat is not None else None,
            "extracted_oil_g": float(oil) if oil is not None else None,
            "oil_yield_percent": measured_yield_or_none(oil, fat),
            "measured_date": chicken.created_at.date().isoformat() if chicken.created_at else None,
            "notes": chicken.research_notes,
        })
    return rows


def to_csv(rows: list[dict]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=EXPORT_COLUMNS, extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: ("" if row.get(k) is None else row[k]) for k in EXPORT_COLUMNS})
    return buffer.getvalue()


def import_csv(db, user_id, text: str) -> dict:
    """Apply researcher measurements to the user's own detected chickens, by detected_chicken_id.

    Valid rows are saved; invalid rows are listed with a reason. A chicken id appearing twice is
    rejected (the later row), so a duplicated line cannot silently overwrite a measurement.
    """
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or "detected_chicken_id" not in reader.fieldnames:
        raise RowError("The CSV needs a detected_chicken_id column (use the exported file as the template).")
    owned = {c.id: c for c in _owned_chickens(db, user_id).all()}
    seen, applied, rejected = set(), 0, []
    for number, row in enumerate(reader, start=2):
        try:
            try:
                cid = int(row["detected_chicken_id"])
            except (TypeError, ValueError):
                raise RowError("detected_chicken_id is not a whole number")
            if cid in seen:
                raise RowError(f"duplicate row for chicken {cid}")
            seen.add(cid)
            chicken = owned.get(cid)
            if chicken is None:
                raise RowError(f"chicken {cid} was not found in your scans")
            values = parse_row(row)
            # Pair check against what is already stored (fat and oil may arrive in separate files).
            fat = values.get("measured_fat_weight_g", chicken.measured_fat_weight_g)
            oil = values.get("measured_oil_weight_g", chicken.measured_oil_weight_g)
            measured_yield_or_none(oil, fat)
            for field, value in values.items():
                setattr(chicken, field, value)
            applied += 1
        except (RowError, OilMeasurementError) as error:
            rejected.append({"row": number, "error": str(error)})
    db.commit()
    return {"applied": applied, "rejected": rejected}
