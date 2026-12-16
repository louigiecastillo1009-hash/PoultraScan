"""Normal scan entry point (DetectionService -> AIPredictionService.predict), application's REAL default configuration.

Software correctness only: identity, routing, counts, raw-versus-truncated weight handling and persistence. The vision call is
stubbed and sockets are blocked, so nothing here measures how accurate any weight, fat or oil value is.
"""
import json

import pytest
from test_final_integration import WEIGHTS, _block_network, _make_db, _scan
from test_scan_validation_integration import _det

from services import assessment_completeness as AC
from services import fat_oil_engine as eng

VIS = {"level": "SUFFICIENT", "edges": ["right"], "reason": "EDGE_CONTACT_MINOR", "geometry_eligible": False,
       "peer_area_ratio": 0.9}


def edge_det(i):
    """A bird touching the right border that adaptive visibility accepted: READY, visual-only eligibility."""
    d = _det(i)
    d["visibility"] = dict(VIS)
    d["visibility_advisory"] = "EDGE_CONTACT"
    d["weight_eligibility"] = "GEOMETRY_EDGE_CLIPPED"
    return d


# ---- the three-chicken scenario (software level) ---------------------------------------------------------------------
@pytest.mark.app_default_config
def test_a_bird_touching_the_edge_is_assessed_like_the_others_and_all_three_identities_are_kept(tmp_path, monkeypatch):
    from models.ai_prediction import AIPrediction
    from models.detected_chicken import DetectedChicken
    seen = []
    db = _make_db(tmp_path, monkeypatch, [1.57, 1.51, 1.62], notes_seen=seen)
    _block_network(monkeypatch)
    out = _scan(db, monkeypatch, [_det(1), _det(2), edge_det(3)])
    assert out["skipped_chickens"] == [] and out["total_detected"] == out["verified_count"] == out["analyzed_count"] == 3
    assert [r["tracking_id"] for r in out["chickens"]] == [1, 2, 3]
    third = out["chickens"][2]
    assert third["validation_status"] == "READY" and third["weight_eligibility"] == "GEOMETRY_EDGE_CLIPPED"
    assert third["visibility"]["level"] == "SUFFICIENT" and third["effective_weight"] == 1.62
    assert third["estimated_fat_g"] is not None and third["effective_oil_ml"] is not None            # local regression ran
    assert out["assessment_coverage"]["all_complete"] and out["assessment_coverage"]["complete_assessments"] == 3
    rows = db.query(AIPrediction).all()
    assert len(rows) == 3 and all(p.estimated_fat_g is not None for p in rows)
    saved = db.query(DetectedChicken).order_by(DetectedChicken.tracking_id).all()
    assert json.loads(saved[2].mask_features)["visibility"]["level"] == "SUFFICIENT"
    assert saved[0].mask_features is None                                                           # unclipped birds carry no extra evidence
    # the weight request told the model about the edge for THAT bird only, as a software fact, never as a weight
    notes = [n for batch in seen for n in batch]
    assert notes[2] and "touches the right edge" in notes[2] and "do not assume the hidden part" in notes[2]
    assert not notes[0] and not notes[1]


@pytest.mark.app_default_config
def test_the_previous_rule_would_have_dropped_the_same_bird_and_we_say_so_honestly(tmp_path, monkeypatch):
    """What the developer saw before: the third bird rejected as 'not fully in view'. The identity stays, the totals say so."""
    db = _make_db(tmp_path, monkeypatch, [1.57, 1.51, 1.62])
    out = _scan(db, monkeypatch, [_det(1), _det(2), _det(3, status="PARTIALLY_VISIBLE")])
    assert out["verified_count"] == 3 and out["analyzed_count"] == 2 and out["needs_rescan_count"] == 1
    skipped = out["skipped_chickens"][0]
    assert skipped["tracking_id"] == 3 and skipped["validation_status"] == "PARTIALLY_VISIBLE" and skipped["requires_rescan"]
    assert out["aggregate_scope"] == "eligible_only" and not out["assessment_coverage"]["all_complete"]
    assert out["assessment_coverage"]["verified_chickens"] == 3                  # never silently reduced to two


# ---- repeated weights: raw is preserved, truncation is the (authorised) reason fat and oil repeat -----------------------------
@pytest.mark.app_default_config
def test_different_raw_weights_share_one_regression_input_but_stay_distinct_internally(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, [1.51, 1.59, 1.62])
    out = _scan(db, monkeypatch, [_det(1), _det(2), _det(3)])
    a, b, c = out["chickens"]
    assert (a["effective_weight"], b["effective_weight"]) == (1.51, 1.59)           # raw (2 dp) preserved, never overwritten
    assert a["fat_oil"]["display_weight_kg"] == b["fat_oil"]["display_weight_kg"] == 1.5    # the one-decimal truncation policy
    assert a["estimated_fat_g"] == b["estimated_fat_g"] and a["estimated_oil_g"] == b["estimated_oil_g"]
    assert c["fat_oil"]["display_weight_kg"] == 1.6 and c["estimated_fat_g"] != a["estimated_fat_g"]
    ta, tb = a["weight_trace"], b["weight_trace"]
    assert (ta["raw_provider_weight_kg"], tb["raw_provider_weight_kg"]) == (1.51, 1.59)
    assert ta["regression_input_kg"] == tb["regression_input_kg"] == 1.5
    assert ta["truncated_before_regression"] and tb["truncated_before_regression"]
    assert ta["detected_chicken_id"] != tb["detected_chicken_id"] and ta["tracking_id"] != tb["tracking_id"]


@pytest.mark.app_default_config
def test_legitimately_identical_raw_weights_are_not_flagged_as_truncation(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, [1.5, 1.5])
    out = _scan(db, monkeypatch, [_det(1), _det(2)])
    assert [r["effective_weight"] for r in out["chickens"]] == [1.5, 1.5]
    assert not any(r["weight_trace"]["truncated_before_regression"] for r in out["chickens"])


@pytest.mark.app_default_config
def test_no_default_weight_exists_a_chicken_without_a_provider_weight_gets_none_and_keeps_its_identity(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, [None, None, None])
    out = _scan(db, monkeypatch, [_det(1), _det(2), _det(3)])
    assert len(out["chickens"]) == 3
    for r in out["chickens"]:
        assert r["effective_weight"] is None and r["estimated_fat_g"] is None and r["effective_oil_ml"] is None
        assert r["weight_trace"]["raw_provider_weight_kg"] is None
        assert r["assessment_completeness"]["state"] != AC.COMPLETE


@pytest.mark.app_default_config
def test_a_missing_individual_response_never_borrows_another_chickens_weight(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, [1.9, None, 2.2])
    full = __import__("services.ai_prediction_service", fromlist=["x"]).observe_chickens

    def observe(crops, notes=None):                 # the model cannot weigh the unclear bird even on the one-crop wide-view fallback
        out, meta = full(crops, notes)
        return ([o if len(crops) == 3 else {**o, "visual_weight_kg": None} for o in out], meta)
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    out = _scan(db, monkeypatch, [_det(1), _det(2), _det(3)])
    a, b, c = out["chickens"]
    assert a["effective_weight"] == 1.9 and c["effective_weight"] == 2.2 and b["effective_weight"] is None
    assert b["estimated_fat_g"] is None and b["tracking_id"] == 2
    assert a["estimated_fat_g"] != c["estimated_fat_g"]


@pytest.mark.app_default_config
def test_result_objects_are_independent_no_shared_mutable_state(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, WEIGHTS[:3])
    out = _scan(db, monkeypatch, [_det(1), _det(2), _det(3)])
    rows = out["chickens"]
    assert len({id(r) for r in rows}) == 3 and len({id(r["fat_oil"]) for r in rows}) == 3
    assert len({id(r["weight_trace"]) for r in rows}) == 3 and len({id(r["assessment_completeness"]) for r in rows}) == 3


# ---- policy bookkeeping the brief asks to document ----------------------------------------------------------------------------
@pytest.mark.app_default_config
def test_regression_effect_of_truncation_is_reported_not_changed(capsys):
    """Informational: how much the approved one-decimal truncation moves fat/oil for raw weights inside one 0.1 kg bin. The
    coefficients and the truncation policy are unchanged; the comparison is printed for the report and the test asserts only the
    policy: one bin gives one answer."""
    print("RAW  PROCESSED  FAT_g(trunc)  FAT_g(raw)  OIL_ml(trunc)  OIL_ml(raw)  FORM")
    for bin_ in ((1.51, 1.55, 1.59), (1.61, 1.65, 1.69), (2.01, 2.05, 2.09)):
        fats = set()
        for raw in bin_:
            t = eng.estimate_fat_oil(raw)
            u = eng._estimate(raw)                       # same regression on the untruncated weight (comparison only)
            fats.add(t["estimated_fat_g"])
            print(raw, t["processed_weight_kg"], t["estimated_fat_g"], u["estimated_fat_g"], t["estimated_oil_ml"],
                  u["estimated_oil_ml"], t.get("regression_form"))
        assert len(fats) == 1 and None not in fats
