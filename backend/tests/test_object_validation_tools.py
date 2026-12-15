"""The two research / safety tools around the validator: the read-only history review and hard-negative collection."""
import csv
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import collect_hard_negatives as hn  # noqa: E402
import review_history_candidates as rv  # noqa: E402


# ------------------------------------------------------------------ hard negatives
def test_split_is_a_function_of_the_photo_so_crops_never_straddle_dev_and_test():
    digest = "a1b2c3d4" + "0" * 56
    assert hn.split_for(digest) == hn.split_for(digest)
    rows = [{"photo_sha256": digest, "review_label": "not_chicken", "reviewer": "r", "crop": f"{i}.jpg"} for i in range(5)]
    assert len({r["split"] for r in hn.finalize_rows(rows)}) == 1


def test_test_split_is_roughly_the_reserved_share():
    digests = [f"{i * 2654435761 % 2 ** 32:08x}" + "0" * 56 for i in range(2000)]
    share = sum(hn.split_for(d) == "test" for d in digests) / len(digests)
    assert 0.15 < share < 0.25


def test_only_human_labelled_rows_are_finalised_never_suggestions():
    base = {"photo_sha256": "0" * 64}
    rows = [{**base, "crop": "a", "suggested": "not_chicken", "review_label": "", "reviewer": ""},            # AI suggestion only
            {**base, "crop": "b", "suggested": "chicken", "review_label": "not_chicken", "reviewer": ""},      # no reviewer named
            {**base, "crop": "c", "suggested": "", "review_label": "banana", "reviewer": "r"},               # not a label
            {**base, "crop": "d", "suggested": "", "review_label": " Not_Chicken ", "reviewer": "r"},
            {**base, "crop": "e", "suggested": "", "review_label": "chicken", "reviewer": "r"}]
    assert [r["crop"] for r in hn.finalize_rows(rows)] == ["d", "e"]


def test_audit_suggestions_are_read_but_kept_separate_from_labels(tmp_path):
    audit = tmp_path / "a.json"
    audit.write_text(json.dumps({"photo": "p.jpg", "object_validation": {"candidates": [
        {"candidate_id": "detection-1", "state": "NOT_CHICKEN", "source": "vision", "box": {"x1": 10.2, "y1": 20.4, "x2": 90, "y2": 90}}]}}))
    assert hn.suggestions_from_audits([str(audit)]) == {("p.jpg", 10, 20): ("NOT_CHICKEN", "vision")}


# ------------------------------------------------------------------ history review (read-only)
def test_the_failure_signature_needs_unclear_health_and_no_weight():
    stand = {"disease": "UNKNOWN", "measured_weight_kg": None, "calibrated_weight_kg": None, "estimated_weight": None,
             "validation_status": "LOW_CONFIDENCE"}
    assert rv.is_candidate(rv.review_signals(stand))
    weighed = {**stand, "calibrated_weight_kg": 1.8}
    assert not rv.is_candidate(rv.review_signals(weighed))                          # unclear but measured: leave alone
    healthy = {**stand, "disease": "HEALTHY"}
    assert not rv.is_candidate(rv.review_signals(healthy))
    assert "classifier_sees_no_chicken" in rv.review_signals({**stand, "classifier": 0.01})


@pytest.fixture
def db():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from database.base import Base
    from models.user import User  # noqa: F401
    from models.farm import Farm  # noqa: F401
    from models.scan_photo import ScanPhoto  # noqa: F401
    from models.detected_chicken import DetectedChicken  # noqa: F401
    from models.ai_prediction import AIPrediction  # noqa: F401
    from models.scan_session import ScanSession, ScanType
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        session.commit()
        yield session


def test_history_review_lists_candidates_and_changes_nothing(db):
    from models.ai_prediction import AIPrediction
    from models.detected_chicken import DetectedChicken
    stand = DetectedChicken(scan_session_id=1, tracking_id=1, confidence=90, bounding_box_x=1, bounding_box_y=1,
                            bounding_box_width=1, bounding_box_height=1, validation_status="LOW_CONFIDENCE")
    hen = DetectedChicken(scan_session_id=1, tracking_id=2, confidence=90, bounding_box_x=1, bounding_box_y=1,
                          bounding_box_width=1, bounding_box_height=1, validation_status="READY", calibrated_weight_kg=1.9)
    db.add_all([stand, hen])
    db.flush()
    db.add_all([AIPrediction(detected_chicken_id=stand.id, disease="UNKNOWN"), AIPrediction(detected_chicken_id=hen.id, disease="HEALTHY")])
    db.commit()
    before = (db.query(DetectedChicken).count(), db.query(AIPrediction).count())
    found = rv.find_candidates(db)
    assert [r["tracking_id"] for r in found] == [1] and "health_unclear" in found[0]["reasons"]
    assert (db.query(DetectedChicken).count(), db.query(AIPrediction).count()) == before
