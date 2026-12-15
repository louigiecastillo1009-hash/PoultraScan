"""Trace multiple-chicken photos through the REAL detection + assessment services and report, per chicken, the first
stage at which weight / fat / oil become unavailable.

    python scripts/trace_group_assessment.py --photos research_local/recognition_eval/flock_multiple/01.jpg ... [--no-live]

Isolated: an in-memory SQLite database and a temporary upload folder; nothing touches a production database. With
`--no-live` the vision providers are not called (observations are reported as unavailable). Without it the app's
configured providers are used (spends free-tier quota, sends the photos to them).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()


def trace_one(path: str, live: bool) -> dict:
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from database.base import Base
    from models.scan_session import ScanSession, ScanType
    import models.user  # noqa: F401
    import models.farm  # noqa: F401
    import models.scan_photo  # noqa: F401
    import models.detected_chicken  # noqa: F401
    import models.ai_prediction  # noqa: F401
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService

    upload = tempfile.mkdtemp(prefix="trace_")
    import utils.image_storage as storage
    import services.ai_prediction_service as svc
    storage.UPLOAD_DIR = upload
    svc.UPLOAD_DIR = upload
    if not live:
        svc.observe_chickens = lambda crops, notes=None: ([None for _ in crops], {"requests": 0, "failed": True, "providers": []})

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    data = open(path, "rb").read()
    with Session(engine) as db:
        db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        db.commit()
        record = {"photo": os.path.basename(os.path.dirname(path)) + "/" + os.path.basename(path), "chickens": []}
        try:
            detected = DetectionService.detect_and_count(db, 1, data, "FRONT", mode="multiple")
        except Exception as exc:  # noqa: BLE001 - reported, not hidden
            record["stopped_at"] = f"detection: {type(exc).__name__}: {str(exc)[:120]}"
            return record
        record["verified_count"] = detected["total_chickens"]
        try:
            result = AIPredictionService.predict(db, 1, "FRONT")
        except Exception as exc:  # noqa: BLE001
            record["stopped_at"] = f"assessment: {type(exc).__name__}: {str(exc)[:120]}"
            return record
        for c in result["chickens"] + result.get("skipped_chickens", []):
            record["chickens"].append({
                "id": c.get("detected_chicken_id"), "validation": c.get("validation_status"),
                "weight": c.get("effective_weight"), "weight_method": c.get("weight_method"),
                "weight_reasons": [r["code"] for r in (c.get("weight_status") or {}).get("reasons", [])],
                "fat_g": (c.get("fat_oil_estimate") or {}).get("estimated_fat_g", c.get("estimated_fat_g")),
                "oil_g": c.get("estimated_oil_g"),
                "oil_reasons": [r["code"] for r in (c.get("oil_status") or {}).get("reasons", [])],
                "analysed": c in result["chickens"],
            })
        record["analyzed_count"] = result.get("analyzed_count")
        record["weighed_count"] = result.get("weighed_count")
    return record


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--photos", nargs="+", required=True)
    ap.add_argument("--no-live", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()
    records = [trace_one(p, not args.no_live) for p in args.photos]
    for r in records:
        print(f"\n{r['photo']}: verified={r.get('verified_count')} analysed={r.get('analyzed_count')} weighed={r.get('weighed_count')} {r.get('stopped_at', '')}")
        for c in r["chickens"]:
            print(f"   chicken {c['id']}: validation={c['validation']} analysed={c['analysed']} weight={c['weight']} ({c['weight_method']}) "
                  f"fat_g={c['fat_g'] if c['fat_g'] is None else round(c['fat_g'], 1)} oil_g={c['oil_g'] if c['oil_g'] is None else round(c['oil_g'], 1)} "
                  f"why_no_weight={c['weight_reasons']} why_no_oil={c['oil_reasons']}")
    if args.out:
        json.dump(records, open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
