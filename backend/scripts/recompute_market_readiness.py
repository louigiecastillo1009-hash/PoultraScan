"""Recompute the stored `market_ready` flag under the current readiness rules (estimated market readiness).

Why: scans saved earlier stored market_ready under older rules. Their detail view already recomputes the status, but the stored flag
drives the history counts, so the two could disagree.

Scope (and nothing else): `ai_predictions.market_ready` and, for the sessions whose flags change, `scan_summaries.market_ready_count`
(adjusted by exactly the number of flips, never recounted, so an already-different summary is not silently rewritten). Weights, fat,
oil, health findings and every other column are not touched; --apply PROVES that by fingerprinting them before and after and
rolling the whole transaction back on any difference.

DRY RUN by default. --apply writes in ONE transaction and first saves a rollback file (old values). --rollback FILE restores them.
Never prints credentials.

Usage (from backend/):
  python scripts/recompute_market_readiness.py                      # dry run
  python scripts/recompute_market_readiness.py --apply [--backup F] # write (one transaction, verified, rollback file saved)
  python scripts/recompute_market_readiness.py --rollback F         # restore the saved old values
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from sqlalchemy import inspect  # noqa: E402

from database.database import SessionLocal  # noqa: E402
from models.ai_prediction import AIPrediction  # noqa: E402
from models.detected_chicken import DetectedChicken  # noqa: E402
from models.scan_summary import ScanSummary  # noqa: E402
from services.ai_prediction_service import AIPredictionService as S  # noqa: E402

FLAG = {"ai_predictions": "market_ready", "scan_summaries": "market_ready_count"}


def fingerprint(db) -> str:
    """Hash of every column of the three tables EXCEPT the two this script is allowed to change."""
    h = hashlib.sha256()
    for model, skip in ((AIPrediction, FLAG["ai_predictions"]), (DetectedChicken, None), (ScanSummary, FLAG["scan_summaries"])):
        cols = sorted(c.key for c in inspect(model).mapper.column_attrs if c.key != skip)
        for row in db.query(model).order_by(model.id).all():
            h.update(repr((model.__tablename__, row.id, [str(getattr(row, c)) for c in cols])).encode())
    return h.hexdigest()


def plan(db, session_id: int | None):
    q = db.query(DetectedChicken, AIPrediction).join(AIPrediction, AIPrediction.detected_chicken_id == DetectedChicken.id)
    if session_id:
        q = q.filter(DetectedChicken.scan_session_id == session_id)
    changes, statuses = [], Counter()
    for chicken, pred in q.order_by(AIPrediction.id).all():
        eff = S._effective_values(chicken, pred)
        healthy = S._is_healthy(pred.disease, float(pred.disease_confidence) if pred.disease_confidence is not None else None)
        r = S._readiness(eff["effective_weight"], healthy, pred.screening_status, eff["weight_method"])
        statuses[r.get("market_status") or "legacy"] += 1
        if bool(pred.market_ready) != bool(r["market_ready"]):
            changes.append({"prediction_id": pred.id, "chicken_id": chicken.id, "session_id": chicken.scan_session_id,
                            "old": pred.market_ready, "new": bool(r["market_ready"]), "status": r.get("market_status")})
    return changes, statuses


def apply_changes(db, changes) -> None:
    delta: dict[int, int] = {}                      # per session: (#flips to ready) - (#flips to not ready)
    for c in changes:
        db.get(AIPrediction, c["prediction_id"]).market_ready = c["new"]
        delta[c["session_id"]] = delta.get(c["session_id"], 0) + (1 if c["new"] else -1)
    for sid, d in delta.items():
        for summary in db.query(ScanSummary).filter(ScanSummary.scan_session_id == sid).all():
            summary.market_ready_count = max(0, (summary.market_ready_count or 0) + d)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback")
    ap.add_argument("--backup")
    ap.add_argument("--session", type=int)
    a = ap.parse_args()
    db = SessionLocal()

    if a.rollback:
        saved = json.load(open(a.rollback))
        before = fingerprint(db)
        try:
            delta: dict[int, int] = {}
            for c in saved["changes"]:
                db.get(AIPrediction, c["prediction_id"]).market_ready = c["old"]
                delta[c["session_id"]] = delta.get(c["session_id"], 0) + (-1 if c["new"] else 1)
            for sid, d in delta.items():
                for s in db.query(ScanSummary).filter(ScanSummary.scan_session_id == sid).all():
                    s.market_ready_count = max(0, (s.market_ready_count or 0) + d)
            db.flush()
            if fingerprint(db) != before:
                raise RuntimeError("rollback touched columns outside the readiness fields")
            db.commit()
        except Exception:
            db.rollback()
            raise
        print(f"ROLLED BACK {len(saved['changes'])} chicken flag(s)")
        return 0

    changes, statuses = plan(db, a.session)
    print("status distribution under the current rules:", dict(statuses))
    print(f"stored flag would change for {len(changes)} chicken(s) in {len({c['session_id'] for c in changes})} session(s): "
          f"{sum(c['new'] for c in changes)} to ready/likely, {sum(not c['new'] for c in changes)} to not ready")
    for c in changes:
        print("  session %(session_id)s chicken %(chicken_id)s: stored %(old)s -> %(new)s (%(status)s)" % c)
    if not a.apply:
        print("dry run: nothing written (use --apply)")
        return 0

    path = a.backup or os.path.join("research_local", "diagnostics",
                                    f"market_readiness_backfill_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    before = fingerprint(db)
    json.dump({"created": datetime.now(timezone.utc).isoformat(), "fingerprint_before": before, "changes": changes}, open(path, "w"), indent=1)
    print("rollback file saved:", path)
    try:
        apply_changes(db, changes)
        db.flush()
        if fingerprint(db) != before:
            raise RuntimeError("a column other than the readiness fields changed")
        db.commit()
    except Exception:
        db.rollback()
        print("FAILED: transaction rolled back, nothing written")
        raise
    verify = SessionLocal()
    left, _ = plan(verify, a.session)
    print(f"APPLIED {len(changes)} flag(s); other columns unchanged (fingerprint identical); remaining differences: {len(left)}")
    return 0 if not left and fingerprint(verify) == before else 1


if __name__ == "__main__":
    raise SystemExit(main())
