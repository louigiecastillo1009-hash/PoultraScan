"""READ-ONLY: list saved chickens in Scan History that MAY have been a non-chicken object.

Before the Chicken Object Validator, a confident detector box on equipment could be saved as "Chicken N" with an
Unclear health result and no weight / fat / oil. This script finds records with that signature so a person can look at
them. It NEVER edits, deletes or re-labels anything; it only writes a CSV for human review.

IMPORTANT: the signature is a review HINT, not a verdict. Real chickens also end up Unclear with no weight (hidden
legs, no marker, poor light). Only a person looking at the photo can say which records are wrong, and only then
should the app's normal edit/delete flow be used on those specific records.

Usage (from backend/, with the usual DB_* environment variables or --db-url):
    python scripts/review_history_candidates.py --out history_review.csv [--rescore --upload-dir static/uploads]
"""
from __future__ import annotations

import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

UNASSESSED = {"UNKNOWN", "CANNOT_ASSESS", "INSUFFICIENT_EVIDENCE"}


def review_signals(row: dict) -> list[str]:
    """Why a saved chicken deserves a human look. Pure: takes plain values, returns reason codes."""
    reasons = []
    if row.get("disease") in UNASSESSED:
        reasons.append("health_unclear")
    if all(row.get(k) in (None, 0) for k in ("measured_weight_kg", "calibrated_weight_kg", "estimated_weight")):
        reasons.append("no_weight")
    if row.get("validation_status") in (None, "LOW_CONFIDENCE"):
        reasons.append("legacy_or_low_confidence_box")
    if row.get("classifier") is not None and row["classifier"] < 0.05:
        reasons.append("classifier_sees_no_chicken")
    return reasons


def is_candidate(reasons: list[str]) -> bool:
    """The reported failure's signature: Unclear health AND no weight (a lone weak signal is not enough)."""
    return "health_unclear" in reasons and "no_weight" in reasons


def find_candidates(session, *, rescore: bool = False, upload_dir: str | None = None):
    from models.ai_prediction import AIPrediction
    from models.detected_chicken import DetectedChicken
    from models.scan_photo import ScanPhoto

    rows = (session.query(DetectedChicken, AIPrediction, ScanPhoto)
            .outerjoin(AIPrediction, AIPrediction.detected_chicken_id == DetectedChicken.id)
            .outerjoin(ScanPhoto, DetectedChicken.scan_photo_id == ScanPhoto.id)
            .order_by(DetectedChicken.scan_session_id, DetectedChicken.tracking_id).all())
    out = []
    for chicken, prediction, photo in rows:
        row = {"disease": getattr(prediction, "disease", None),
               "measured_weight_kg": chicken.measured_weight_kg, "calibrated_weight_kg": chicken.calibrated_weight_kg,
               "estimated_weight": getattr(prediction, "estimated_weight", None),
               "validation_status": chicken.validation_status,
               "classifier": _rescore(chicken, photo, upload_dir) if rescore else None}
        reasons = review_signals(row)
        if is_candidate(reasons):
            out.append({"scan_session_id": chicken.scan_session_id, "detected_chicken_id": chicken.id,
                        "tracking_id": chicken.tracking_id, "photo": getattr(photo, "image_url", None),
                        "health": row["disease"], "validation_status": chicken.validation_status,
                        "classifier_score": row["classifier"], "reasons": ";".join(reasons)})
    return out


def _rescore(chicken, photo, upload_dir):
    """Local on-device classifier score of the saved crop (None when the file or classifier is unavailable)."""
    try:
        import cv2
        from scan_cv import gate
        path = os.path.join(upload_dir or "", os.path.basename(getattr(photo, "image_url", "") or ""))
        image = cv2.imread(path)
        if image is None or not gate.available():
            return None
        x, y, w, h = chicken.bounding_box_x, chicken.bounding_box_y, chicken.bounding_box_width, chicken.bounding_box_height
        crop = image[max(0, int(y - h / 2)):int(y + h / 2), max(0, int(x - w / 2)):int(x + w / 2)]
        score = gate.chicken_score(crop)
        return None if score is None else round(score, 3)
    except Exception:  # noqa: BLE001 - a hint only
        return None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db-url")
    ap.add_argument("--out", default="history_review.csv")
    ap.add_argument("--rescore", action="store_true")
    ap.add_argument("--upload-dir")
    args = ap.parse_args()
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    if args.db_url:
        engine = create_engine(args.db_url)
    else:
        from database.database import engine
    with Session(engine) as session:
        rows = find_candidates(session, rescore=args.rescore, upload_dir=args.upload_dir)
    with open(args.out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["scan_session_id", "detected_chicken_id", "tracking_id", "photo", "health",
                                                    "validation_status", "classifier_score", "reasons"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} saved chickens listed for human review in {args.out} (nothing was changed)")


if __name__ == "__main__":
    main()
