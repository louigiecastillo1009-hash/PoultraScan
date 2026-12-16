"""Automatic research-dataset collection with human Accept / Reject review.

Two independent states per sample:
  eligibility_status  ELIGIBLE | INELIGIBLE   - SUPERVISED-TRAINING eligibility, from OBJECTIVE evidence only
  review_status       PENDING | ACCEPTED | REJECTED - research review, decided by the chicken's owner

Every completed scan can be reviewed (Accept / Reject), whatever it measured:
  verified weight (scale / typed)  -> may become a supervised weight label once ACCEPTED *and* ELIGIBLE
  estimated weight only            -> ACCEPTED means "keep for research / later verification"; never a label
  no usable weight                 -> ACCEPTED keeps the eligible image/detection features for research; never a label
  REJECTED                         -> excluded from every dataset
A sample trains only when review is ACCEPTED *and* eligibility is ELIGIBLE. Accept re-checks eligibility on the stored
scan data (no AI/CV is re-run), so human approval can never turn an AI estimate into a measurement.

Label rule: the label is a reliably read scale display or a weight the farmer typed. AI estimates (Gemini, OpenRouter,
regression) are kept in ``ai_estimate_kg`` for accuracy comparison and are never labels.
Leakage rule: features come from the chicken mask only; the scale reading is the label, never a feature.
Photographs are never copied. The database is authoritative; CSV files are reproducible artifacts of it.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from datetime import datetime, timezone

from models.ai_prediction import AIPrediction
from models.detected_chicken import DetectedChicken
from models.scan_session import ScanSession, ScanStatus
from models.research_sample import ResearchSample, ResearchSampleEvent
from services import research_data, weight_selection
from services.research_regression import assert_no_leakage
from services.weight_evidence import mask_data

MIN_KG, MAX_KG = 0.2, 15.0
FEATURES = ["mask_area_frac", "mask_long_rel", "mask_aspect", "mask_solidity", "mask_box_fill"]
ACCEPTABLE_FRAMING = ("READY", "PARTIALLY_VISIBLE", "LOW_CONFIDENCE")
CSV_COLUMNS = ["id", "group_id", "actual_kg", "label_source", "ai_estimate_kg"] + FEATURES
assert_no_leakage(FEATURES)


class DecisionError(ValueError):
    """Invalid decision value."""


class NotEligible(Exception):
    """Kept for API compatibility. Accept is no longer refused for a missing weight label (research acceptance is
    separate from training eligibility); it is raised only when the chicken record itself no longer exists."""

    def __init__(self, reasons):
        super().__init__("Not eligible for regression")
        self.reasons = reasons


def _screening(prediction) -> dict:
    try:
        return json.loads(prediction.health_screening) if prediction is not None and prediction.health_screening else {}
    except (TypeError, ValueError):
        return {}


def _features(chicken) -> dict | None:
    """Chicken-only features from the stored mask data, or None when there is no reliable outline."""
    data = mask_data(chicken)
    seg = data if data.get("reliable") else ((data.get("top_view") or {}).get("segmentation") or {})
    if not seg.get("reliable"):
        return None
    try:
        long_px, short_px = float(seg["oriented_length_px"]), float(seg["oriented_width_px"])
        area_px = float(seg["mask_area_px"])
        pixels = area_px / float(seg["mask_area_fraction"])          # whole-image pixel count (size is not stored)
        feats = {"mask_area_frac": float(seg["mask_area_fraction"]), "mask_long_rel": long_px / pixels ** 0.5,
                 "mask_aspect": float(seg["length_to_width"]), "mask_solidity": float(seg["solidity"]),
                 "mask_box_fill": area_px / (long_px * short_px)}
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None
    return feats if all(math.isfinite(v) and v > 0 for v in feats.values()) else None


def _ai_estimate(prediction) -> float | None:
    try:
        return float(prediction.estimated_weight) if prediction is not None and prediction.estimated_weight is not None else None
    except (TypeError, ValueError):
        return None


def eligibility(chicken, prediction) -> dict:
    """{eligible, reasons[], label_kg, label_source, label_verification, features, ai_estimate_kg}. Pure; never raises."""
    reasons = []
    label, source, verification = None, None, None
    screening = _screening(prediction)
    if chicken.measured_weight_kg is not None:
        label, source, verification = float(chicken.measured_weight_kg), "user", "user"
    else:
        scale = weight_selection.verified_scale(screening)
        if scale is None:
            reasons.append("no_verified_scale_reading")
        else:
            label, source, verification = scale["kg"], "scale", scale["verification"]
    if label is not None and not (MIN_KG <= label <= MAX_KG):
        reasons.append("weight_out_of_range")
    features = _features(chicken)
    if features is None:
        reasons.append("no_reliable_chicken_outline")
    if chicken.validation_status and chicken.validation_status not in ACCEPTABLE_FRAMING:
        reasons.append(f"framing_{chicken.validation_status.lower()}")
    if (screening.get("scale_reading") or {}).get("dual_vision_conflict"):
        reasons.append("second_reader_disagrees")
    ok = not reasons
    ai_estimate = _ai_estimate(prediction)
    # What kind of weight evidence this chicken has (independent of whether it may train a model).
    basis = "verified" if label is not None and MIN_KG <= label <= MAX_KG else ("estimated" if ai_estimate is not None else "none")
    return {"eligible": ok, "reasons": reasons, "label_kg": label if ok else None, "label_source": source if ok else None,
            "label_verification": verification if ok else None, "features": features, "ai_estimate_kg": ai_estimate,
            "weight_basis": basis}


def _basis(sample: ResearchSample) -> str:
    """verified | estimated | none, derived from the stored sample (no schema change)."""
    if sample.label_kg is not None:
        return "verified"
    return "estimated" if sample.ai_estimate_kg is not None else "none"


def _apply(sample: ResearchSample, verdict: dict):
    sample.eligibility_status = "ELIGIBLE" if verdict["eligible"] else "INELIGIBLE"
    sample.eligibility_reasons = ",".join(verdict["reasons"])[:255] or None
    sample.label_kg, sample.label_source = verdict["label_kg"], verdict["label_source"]
    sample.label_verification = verdict["label_verification"]
    sample.ai_estimate_kg = verdict["ai_estimate_kg"]
    sample.features = json.dumps(verdict["features"], separators=(",", ":")) if verdict["features"] else None


def _latest_prediction(db, chicken_id):
    return (db.query(AIPrediction).filter(AIPrediction.detected_chicken_id == chicken_id)
            .order_by(AIPrediction.id.desc()).first())


def _group(chicken) -> str:
    return chicken.bird_tag or f"det{chicken.id}"         # a known animal id groups its photos; otherwise one group each


def sync(db, user_id: int, scan_session_id: int | None = None, chicken_ids: list[int] | None = None) -> dict:
    """Collect chickens as research samples. Idempotent. Existing ACCEPTED/REJECTED reviews are never touched; PENDING
    samples are re-evaluated so a later-corrected scan can become eligible."""
    # Only chickens of a successfully COMPLETED scan become research samples: a scan rejected by the final completeness gate
    # (FAILED) or still open (PROCESSING) never enters the regression dataset.
    q = research_data._owned_chickens(db, user_id).filter(ScanSession.status == ScanStatus.COMPLETED)
    if scan_session_id is not None:
        q = q.filter(DetectedChicken.scan_session_id == scan_session_id)
    if chicken_ids is not None:
        q = q.filter(DetectedChicken.id.in_(chicken_ids))
    existing = {s.detected_chicken_id: s for s in db.query(ResearchSample).filter(ResearchSample.user_id == user_id)}
    created = updated = 0
    for chicken in q.order_by(DetectedChicken.id).all():
        verdict = eligibility(chicken, _latest_prediction(db, chicken.id))
        sample = existing.get(chicken.id)
        if sample is None:
            sample = ResearchSample(detected_chicken_id=chicken.id, scan_session_id=chicken.scan_session_id,
                                    user_id=user_id, group_id=_group(chicken), review_status="PENDING")
            scan = db.get(ScanSession, chicken.scan_session_id) if chicken.scan_session_id else None
            sample.farm_id = scan.farm_id if scan else None
            _apply(sample, verdict)
            db.add(sample)
            created += 1
        elif sample.review_status == "PENDING":
            before = (sample.eligibility_status, sample.label_kg)
            _apply(sample, verdict)
            updated += before != (sample.eligibility_status, sample.label_kg)
    db.commit()
    return {"created": created, "updated": updated}


def review(db, user_id: int, sample_id: int, decision: str, reason: str | None = None) -> ResearchSample:
    """Accept / Reject. Owner-only, idempotent, re-validates eligibility on Accept, records history."""
    if decision not in ("ACCEPTED", "REJECTED"):
        raise DecisionError("decision must be ACCEPTED or REJECTED")
    sample = db.query(ResearchSample).filter(ResearchSample.id == sample_id, ResearchSample.user_id == user_id).first()
    if sample is None:
        raise LookupError("Research sample not found")
    if decision == "ACCEPTED":
        chicken = db.get(DetectedChicken, sample.detected_chicken_id)
        verdict = eligibility(chicken, _latest_prediction(db, chicken.id)) if chicken else {
            "eligible": False, "reasons": ["scan_missing"], "label_kg": None, "label_source": None,
            "label_verification": None, "features": None, "ai_estimate_kg": None}
        _apply(sample, verdict)
        if chicken is None:
            db.commit()
            raise NotEligible(verdict["reasons"])
        # Otherwise accept for research. Training still needs an ELIGIBLE sample (see approved_rows).
    if sample.review_status == decision:
        db.commit()
        return sample                                     # repeated click: no second event, no duplicate row
    db.add(ResearchSampleEvent(sample_id=sample.id, reviewer_id=user_id, from_status=sample.review_status,
                               to_status=decision, reason=(reason or "").strip()[:120] or None))
    sample.review_status = decision
    sample.reviewed_by = user_id
    sample.reviewed_at = datetime.now(timezone.utc)
    text = (reason or "").strip()[:120]
    sample.reject_reason = (text or None) if decision == "REJECTED" else None
    db.commit()
    return sample


def _public(s: ResearchSample) -> dict:
    return {"id": s.id, "detected_chicken_id": s.detected_chicken_id, "scan_session_id": s.scan_session_id,
            "review_status": s.review_status, "eligibility_status": s.eligibility_status,
            "eligibility_reasons": (s.eligibility_reasons or "").split(",") if s.eligibility_reasons else [],
            "label_kg": float(s.label_kg) if s.label_kg is not None else None, "label_source": s.label_source,
            "label_verification": s.label_verification,
            "weight_basis": _basis(s), "training_eligible": s.eligibility_status == "ELIGIBLE",
            "ai_estimate_kg": float(s.ai_estimate_kg) if s.ai_estimate_kg is not None else None,
            "features": json.loads(s.features) if s.features else None, "group_id": s.group_id,
            "reject_reason": s.reject_reason}


def for_scan(db, user_id: int, scan_session_id: int) -> list[dict]:
    """Collect (idempotent) then return this scan's samples for the results screen."""
    sync(db, user_id, scan_session_id)
    q = db.query(ResearchSample).filter(ResearchSample.user_id == user_id, ResearchSample.scan_session_id == scan_session_id)
    return [_public(s) for s in q.order_by(ResearchSample.id)]


def for_chickens(db, user_id: int, chicken_ids: list[int]) -> list[dict]:
    """Collect (idempotent) and return the research state of specific chickens (the results screen). Owner-scoped."""
    ids = sorted({int(i) for i in chicken_ids})[:50]
    if not ids:
        return []
    sync(db, user_id, chicken_ids=ids)
    q = db.query(ResearchSample).filter(ResearchSample.user_id == user_id, ResearchSample.detected_chicken_id.in_(ids))
    return [_public(s) for s in q.order_by(ResearchSample.id)]


def review_scan(db, user_id: int, scan_session_id: int, decision: str, reason: str | None = None) -> list[dict]:
    """Accept / Reject every chicken of one scan in one call (the scan-level Regression Data buttons). Owner-only.
    Each chicken keeps its own sample, status and history; removed detections are not reviewed."""
    if decision not in ("ACCEPTED", "REJECTED"):
        raise DecisionError("decision must be ACCEPTED or REJECTED")
    samples = for_scan(db, user_id, scan_session_id)
    if not samples:
        raise LookupError("Research sample not found")
    for sample in samples:
        review(db, user_id, sample["id"], decision, reason)
    return for_scan(db, user_id, scan_session_id)


def list_samples(db, user_id: int, review_status: str | None = None) -> list[dict]:
    q = db.query(ResearchSample).filter(ResearchSample.user_id == user_id)
    if review_status:
        q = q.filter(ResearchSample.review_status == review_status)
    return [_public(s) for s in q.order_by(ResearchSample.id)]


def history(db, user_id: int, sample_id: int) -> list[dict]:
    owned = db.query(ResearchSample.id).filter(ResearchSample.id == sample_id, ResearchSample.user_id == user_id).first()
    if owned is None:
        raise LookupError("Research sample not found")
    return [{"from": e.from_status, "to": e.to_status, "reviewer_id": e.reviewer_id, "reason": e.reason,
             "at": e.created_at.isoformat() if e.created_at else None}
            for e in db.query(ResearchSampleEvent).filter(ResearchSampleEvent.sample_id == sample_id).order_by(ResearchSampleEvent.id)]


def approved_rows(db, user_id: int) -> list[dict]:
    """The training set: review ACCEPTED *and* eligibility ELIGIBLE *and* a real label and features. Nothing else."""
    out = []
    for s in db.query(ResearchSample).filter(ResearchSample.user_id == user_id, ResearchSample.review_status == "ACCEPTED",
                                             ResearchSample.eligibility_status == "ELIGIBLE").order_by(ResearchSample.id):
        if s.label_kg is None or not s.features or s.label_source not in ("scale", "user"):
            continue
        out.append({"id": f"rs{s.id}", "group_id": s.group_id or f"rs{s.id}", "actual_kg": float(s.label_kg),
                    "label_source": s.label_source, "ai_estimate_kg": float(s.ai_estimate_kg) if s.ai_estimate_kg is not None else None,
                    **json.loads(s.features)})
    return out


training_rows = approved_rows


def stats(db, user_id: int) -> dict:
    samples = db.query(ResearchSample).filter(ResearchSample.user_id == user_id).all()
    count = lambda pred: sum(1 for s in samples if pred(s))  # noqa: E731
    return {"total": len(samples), "pending": count(lambda s: s.review_status == "PENDING" and s.eligibility_status == "ELIGIBLE"),
            "accepted": count(lambda s: s.review_status == "ACCEPTED"), "rejected": count(lambda s: s.review_status == "REJECTED"),
            "ineligible": count(lambda s: s.eligibility_status == "INELIGIBLE"),
            "research_pending": count(lambda s: s.review_status == "PENDING"),
            "research_accepted_not_for_training": count(lambda s: s.review_status == "ACCEPTED" and s.eligibility_status != "ELIGIBLE"),
            "in_training_set": len(approved_rows(db, user_id)),
            "note": "Sample counts are not evidence of model accuracy; accuracy needs held-out evaluation."}


def _safe(value):
    """CSV-injection guard for text cells (numbers pass through untouched)."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def to_csv(rows: list[dict]) -> str:
    out = io.StringIO()
    wr = csv.DictWriter(out, fieldnames=CSV_COLUMNS, extrasaction="ignore", lineterminator="\n")
    wr.writeheader()
    for r in rows:
        wr.writerow({k: _safe(r.get(k)) if r.get(k) is not None else "" for k in CSV_COLUMNS})
    return out.getvalue()


def dataset_version(rows: list[dict]) -> str:
    """Reproducible: the same approved rows always give the same version, in any order."""
    return hashlib.sha256(to_csv(sorted(rows, key=lambda r: r["id"])).encode()).hexdigest()[:12]
