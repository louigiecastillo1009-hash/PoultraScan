import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.base import Base
from models.ai_prediction import AIPrediction
from models.detected_chicken import DetectedChicken
from models.farm import Farm
from models.research_sample import ResearchSample, ResearchSampleEvent
from models.scan_photo import ScanPhoto  # noqa: F401  (tables must exist for the foreign keys)
from models.scan_session import ScanSession, ScanStatus, ScanType
from models.user import User  # noqa: F401
from services import research_collection as rc

SEG = {"reliable": True, "mask_area_px": 120000, "mask_area_fraction": 0.1, "oriented_length_px": 900.0,
       "oriented_width_px": 600.0, "length_to_width": 1.5, "solidity": 0.8}
SCALE_OK = {"scale_reading": {"status": "SUGGESTED", "suggested_weight_kg": 1.615, "display_type": "digital"}}


@pytest.fixture()
def db():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Farm(id=1, user_id=1, farm_name="A", location="x", capacity=10))
        session.add(Farm(id=2, user_id=2, farm_name="B", location="x", capacity=10))
        session.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD, status=ScanStatus.COMPLETED))
        session.add(ScanSession(id=2, farm_id=2, scan_type=ScanType.UPLOAD, status=ScanStatus.COMPLETED))
        session.commit()
        yield session


def add_chicken(db, cid, seg=SEG, screening=SCALE_OK, session_id=1, measured=None, status="READY", ai=None, tag=None):
    db.add(DetectedChicken(id=cid, scan_session_id=session_id, measured_weight_kg=measured, validation_status=status,
                           bird_tag=tag, mask_features=json.dumps(seg) if seg is not None else None))
    db.add(AIPrediction(detected_chicken_id=cid, disease="Healthy", estimated_weight=ai,
                        health_screening=json.dumps(screening) if screening is not None else None))
    db.commit()


def only(db, user=1):
    return rc.list_samples(db, user)[0]


# --- Test 1: accept a valid scale measurement -------------------------------------------------------------
def test_valid_scale_reading_is_eligible_accepted_and_becomes_the_training_label(db):
    add_chicken(db, 1, ai=1.5)
    rc.sync(db, 1)
    s = only(db)
    assert s["review_status"] == "PENDING" and s["eligibility_status"] == "ELIGIBLE" and s["label_kg"] == 1.615
    assert rc.approved_rows(db, 1) == []                                  # pending is not training data
    rc.review(db, 1, s["id"], "ACCEPTED")
    rows = rc.approved_rows(db, 1)
    assert rows[0]["actual_kg"] == 1.615 and rows[0]["label_source"] == "scale"
    assert rows[0]["ai_estimate_kg"] == 1.5                                # preserved separately, never the label
    assert set(rc.FEATURES) <= set(rows[0])


# --- Test 2: reject ---------------------------------------------------------------------------------------
def test_reject_excludes_from_training_and_keeps_the_scan(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    rc.review(db, 1, only(db)["id"], "REJECTED", "hand on bird")
    assert rc.approved_rows(db, 1) == [] and only(db)["reject_reason"] == "hand on bird"
    assert db.get(DetectedChicken, 1) is not None and db.query(AIPrediction).count() == 1


# --- Test 3: AI-only estimate is never a label; research Accept cannot turn it into one ------------------------
def test_ai_only_weight_can_be_accepted_for_research_but_never_trains(db):
    add_chicken(db, 1, screening={"estimated_weight": 1.5}, ai=1.5)
    rc.sync(db, 1)
    s = only(db)
    assert s["eligibility_status"] == "INELIGIBLE" and s["label_kg"] is None and s["ai_estimate_kg"] == 1.5
    assert s["weight_basis"] == "estimated" and s["training_eligible"] is False
    accepted = rc.review(db, 1, s["id"], "ACCEPTED")                     # research acceptance is always available
    assert accepted.review_status == "ACCEPTED" and accepted.eligibility_status == "INELIGIBLE"
    assert "no_verified_scale_reading" in only(db)["eligibility_reasons"]
    assert only(db)["label_kg"] is None and rc.approved_rows(db, 1) == []   # ...but it is NEVER a supervised label


def test_a_scan_with_no_usable_weight_can_still_be_reviewed_and_stays_out_of_training(db):
    add_chicken(db, 1, screening=None, ai=None)
    rc.sync(db, 1)
    s = only(db)
    assert s["weight_basis"] == "none" and s["training_eligible"] is False
    assert rc.review(db, 1, s["id"], "ACCEPTED").review_status == "ACCEPTED"
    assert rc.approved_rows(db, 1) == []
    assert rc.stats(db, 1)["research_accepted_not_for_training"] == 1


def test_rejected_research_is_excluded_everywhere(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    sid = only(db)["id"]
    rc.review(db, 1, sid, "REJECTED")
    assert rc.approved_rows(db, 1) == [] and only(db)["review_status"] == "REJECTED"


def test_verified_weight_basis_and_training_eligibility_are_reported(db):
    add_chicken(db, 1, ai=1.5)
    rc.sync(db, 1)
    s = only(db)
    assert s["weight_basis"] == "verified" and s["training_eligible"] is True


def test_reviewing_a_whole_scan_keeps_each_chicken_independent(db):
    add_chicken(db, 1)                                                         # verified scale reading
    add_chicken(db, 2, screening={"estimated_weight": 1.5}, ai=1.5)            # estimate only
    add_chicken(db, 3, screening=None, ai=None)                                # nothing usable
    out = rc.review_scan(db, 1, 1, "ACCEPTED")
    assert [s["review_status"] for s in out] == ["ACCEPTED"] * 3
    assert [r["id"] for r in rc.approved_rows(db, 1)] == [f"rs{out[0]['id']}"]  # only the verified chicken may train
    assert [s["weight_basis"] for s in out] == ["verified", "estimated", "none"]
    rc.review_scan(db, 1, 1, "REJECTED")
    assert rc.approved_rows(db, 1) == []


def test_bulk_review_cannot_touch_another_farmers_scan(db):
    add_chicken(db, 1, session_id=1)
    add_chicken(db, 2, session_id=2)
    rc.sync(db, 1)
    with pytest.raises(LookupError):
        rc.review_scan(db, 2, 1, "ACCEPTED")                                   # user 2 does not own scan 1
    assert rc.list_samples(db, 1)[0]["review_status"] == "PENDING"


# --- Test 4: duplicate acceptance -------------------------------------------------------------------------
def test_repeated_accept_is_idempotent_and_creates_no_duplicates(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    rc.sync(db, 1)
    sid = only(db)["id"]
    for _ in range(3):
        rc.review(db, 1, sid, "ACCEPTED")
    assert db.query(ResearchSample).count() == 1 and len(rc.approved_rows(db, 1)) == 1
    assert db.query(ResearchSampleEvent).count() == 1                        # one history entry, not three
    db.add(ResearchSample(detected_chicken_id=1, user_id=1, review_status="PENDING", eligibility_status="ELIGIBLE"))
    with pytest.raises(IntegrityError):
        db.commit()


# --- Test 5: unreadable scale ---------------------------------------------------------------------------
@pytest.mark.parametrize("screening", [
    {"scale_reading": {"status": "NOT_LEGIBLE"}},
    {"scale_reading": {"status": "AMBIGUOUS", "suggested_weight_kg": 16.1}},
    {"scale_reading": {**SCALE_OK["scale_reading"], "price_check": False}},
    {"scale_reading": {**SCALE_OK["scale_reading"], "dual_vision_conflict": True}},
    {"scale_reading": {"status": "MULTIPLE_CHICKENS", "suggested_weight_kg": 1.6}},          # wrong scale-to-chicken association
    {"scale_reading": {"status": "ANALOG_DETECTED"}},
    None,
])
def test_unreadable_or_unsafe_scale_never_yields_a_label(db, screening):
    add_chicken(db, 1, screening=screening)
    rc.sync(db, 1)
    s = only(db)
    assert s["eligibility_status"] == "INELIGIBLE" and s["label_kg"] is None
    rc.review(db, 1, s["id"], "ACCEPTED")                                    # research acceptance only...
    assert only(db)["eligibility_status"] == "INELIGIBLE" and only(db)["label_kg"] is None
    assert rc.approved_rows(db, 1) == []                                      # ...an unsafe reading never becomes a label


@pytest.mark.parametrize("kwargs,reason", [
    ({"screening": {"scale_reading": {**SCALE_OK["scale_reading"], "suggested_weight_kg": 40.0}}}, "weight_out_of_range"),
    ({"seg": {"reliable": False}}, "no_reliable_chicken_outline"),
    ({"seg": None}, "no_reliable_chicken_outline"),
    ({"seg": {**SEG, "mask_area_px": "bad"}}, "no_reliable_chicken_outline"),
    ({"seg": {**SEG, "length_to_width": 0}}, "no_reliable_chicken_outline"),
    ({"status": "OBSTRUCTED"}, "framing_obstructed"),
])
def test_other_eligibility_failures(db, kwargs, reason):
    add_chicken(db, 1, **kwargs)
    verdict = rc.eligibility(db.get(DetectedChicken, 1), db.query(AIPrediction).first())
    assert not verdict["eligible"] and reason in verdict["reasons"] and verdict["label_kg"] is None


def test_optional_depth_calibration_landmarks_are_not_required(db):
    add_chicken(db, 1, seg=SEG)                                          # no depth / geometry / landmarks / marker
    assert rc.eligibility(db.get(DetectedChicken, 1), db.query(AIPrediction).first())["eligible"]


def test_farmer_typed_weight_is_a_label(db):
    add_chicken(db, 1, screening=None, measured=1.5)
    rc.sync(db, 1)
    s = only(db)
    assert s["label_source"] == "user" and s["label_kg"] == 1.5 and s["eligibility_status"] == "ELIGIBLE"


# --- Test 6: accepted then rejected -----------------------------------------------------------------------
def test_accepted_then_rejected_leaves_future_datasets_and_keeps_history(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    sid = only(db)["id"]
    rc.review(db, 1, sid, "ACCEPTED")
    v1 = rc.dataset_version(rc.approved_rows(db, 1))
    rc.review(db, 1, sid, "REJECTED", "mistake")
    assert rc.approved_rows(db, 1) == []
    assert rc.dataset_version(rc.approved_rows(db, 1)) != v1                  # dataset version changes
    assert [(e["from"], e["to"]) for e in rc.history(db, 1, sid)] == [("PENDING", "ACCEPTED"), ("ACCEPTED", "REJECTED")]
    rc.review(db, 1, sid, "ACCEPTED")                                         # rejected -> accepted only via eligibility recheck
    assert len(rc.approved_rows(db, 1)) == 1 and rc.dataset_version(rc.approved_rows(db, 1)) == v1


def test_rejected_to_accepted_is_rechecked_and_no_longer_trains_when_ineligible(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    sid = only(db)["id"]
    rc.review(db, 1, sid, "REJECTED")
    db.query(DetectedChicken).filter_by(id=1).one().mask_features = json.dumps({"reliable": False})
    db.commit()
    rc.review(db, 1, sid, "ACCEPTED")                                         # eligibility is re-evaluated on Accept
    assert only(db)["review_status"] == "ACCEPTED" and only(db)["eligibility_status"] == "INELIGIBLE"
    assert rc.approved_rows(db, 1) == []                                      # the stale ELIGIBLE state cannot leak into training


def test_sync_never_overrides_a_human_decision(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    rc.review(db, 1, only(db)["id"], "REJECTED")
    rc.sync(db, 1)
    assert only(db)["review_status"] == "REJECTED"


# --- Test 7/8: failure and restart: the database is the source of truth ------------------------------------------
def test_dataset_regenerates_identically_from_the_database_after_restart_and_retry(tmp_path):
    url = f"sqlite:///{tmp_path / 'r.db'}"
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(Farm(id=1, user_id=1, farm_name="A", location="x", capacity=10))
        db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD, status=ScanStatus.COMPLETED))
        db.commit()
        add_chicken(db, 1)
        rc.sync(db, 1)
        rc.review(db, 1, only(db)["id"], "ACCEPTED")
        before = rc.to_csv(rc.approved_rows(db, 1))
    engine.dispose()
    engine2 = create_engine(url)                                              # "server restart"
    with Session(engine2) as db:
        assert only(db)["review_status"] == "ACCEPTED"
        assert rc.to_csv(rc.approved_rows(db, 1)) == before                    # artifact is reproducible; a retry adds nothing
        assert rc.sync(db, 1) == {"created": 0, "updated": 0}


# --- Test 9: authorization ---------------------------------------------------------------------------------
def test_other_users_cannot_read_or_modify_samples(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    sid = only(db)["id"]
    with pytest.raises(LookupError):
        rc.review(db, 2, sid, "ACCEPTED")
    with pytest.raises(LookupError):
        rc.history(db, 2, sid)
    assert rc.sync(db, 2) == {"created": 0, "updated": 0} and rc.list_samples(db, 2) == []
    assert only(db)["review_status"] == "PENDING" and db.query(ResearchSampleEvent).count() == 0
    with pytest.raises(rc.DecisionError):
        rc.review(db, 1, sid, "PENDING")
    with pytest.raises(LookupError):
        rc.review(db, 1, 999, "REJECTED")


def test_for_scan_is_scoped_to_the_scan_and_the_owner(db):
    add_chicken(db, 1, session_id=1)
    add_chicken(db, 2, session_id=2)
    assert [s["detected_chicken_id"] for s in rc.for_scan(db, 1, 1)] == [1]
    assert rc.for_scan(db, 1, 2) == []                                         # scan 2 belongs to user 2


# --- Test 10: compatibility with the existing regression code, leakage, CSV safety ---------------------------------
def test_approved_dataset_feeds_the_existing_regression_code(db):
    from services import research_regression as rr
    for i, (kg, frac) in enumerate([(1.0, .05), (1.5, .08), (2.0, .11), (2.5, .14)], start=1):
        add_chicken(db, i, seg={**SEG, "mask_area_fraction": frac, "mask_area_px": frac * 1_200_000},
                    screening={"scale_reading": {"status": "SUGGESTED", "suggested_weight_kg": kg}})
    rc.sync(db, 1)
    for s in rc.list_samples(db, 1):
        rc.review(db, 1, s["id"], "ACCEPTED")
    rows = rc.approved_rows(db, 1)
    out = rr.loo_evaluate(rows, ["mask_area_frac"], "linear", groups=[r["group_id"] for r in rows])
    assert out["n_predicted"] == 4 and out["metrics"]["mape_pct"] < 5


def test_features_never_contain_scale_or_label_information(db):
    add_chicken(db, 1)
    rc.sync(db, 1)
    rc.review(db, 1, only(db)["id"], "ACCEPTED")
    row = rc.approved_rows(db, 1)[0]
    features = {k: row[k] for k in rc.FEATURES}
    assert 1.615 not in features.values()
    assert not any(w in k for k in rc.FEATURES for w in ("scale", "price", "weight", "label", "actual"))
    assert rc.to_csv([row]).splitlines()[0] == ",".join(rc.CSV_COLUMNS)


def test_csv_injection_is_neutralised():
    row = {"id": "rs1", "group_id": "=cmd|' /C calc'!A0", "actual_kg": 1.5, "label_source": "scale", "ai_estimate_kg": None,
           **{f: 0.5 for f in rc.FEATURES}}
    assert "'=cmd" in rc.to_csv([row]) and ",=cmd" not in rc.to_csv([row])


def test_same_animal_photos_share_a_group(db):
    add_chicken(db, 1, tag="bird-7")
    add_chicken(db, 2, tag="bird-7")
    rc.sync(db, 1)
    assert {s["group_id"] for s in rc.list_samples(db, 1)} == {"bird-7"}


def test_stats_separate_pending_accepted_rejected_and_ineligible(db):
    add_chicken(db, 1)
    add_chicken(db, 2)
    add_chicken(db, 3, screening=None)
    rc.sync(db, 1)
    s = rc.list_samples(db, 1)
    rc.review(db, 1, s[0]["id"], "ACCEPTED")
    rc.review(db, 1, s[1]["id"], "REJECTED")
    st = rc.stats(db, 1)
    assert (st["total"], st["accepted"], st["rejected"], st["ineligible"], st["in_training_set"], st["pending"]) == (3, 1, 1, 1, 1, 0)


def test_for_chickens_is_owner_scoped_and_capped(db):
    add_chicken(db, 1, session_id=1)
    add_chicken(db, 2, session_id=2)
    assert [x["detected_chicken_id"] for x in rc.for_chickens(db, 1, [1, 2, 999])] == [1]      # chicken 2 is another farm's
    assert rc.for_chickens(db, 1, []) == []
    assert db.query(ResearchSample).filter_by(detected_chicken_id=2).count() == 0
