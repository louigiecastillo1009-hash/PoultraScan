"""Completeness validator, local fat/oil independence from AI providers, perspective evidence, and a six-chicken scan.

SOFTWARE and ARITHMETIC correctness only, on synthetic fixtures. Nothing here measures biological accuracy, and no
provider is contacted (the vision call is a stub; sockets are blocked in the outage tests).
"""
import json
import socket
from types import SimpleNamespace

import pytest

from services import assessment_completeness as AC
from services import fat_oil_engine as eng
from services import perspective_evidence as PE

FLAG = "ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION"


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.delenv("FAT_OIL_ESTIMATION_ENABLED", raising=False)
    monkeypatch.setenv(FLAG, "true")          # controlled local testing of the authorised experimental pathway
    eng.reset_cache()
    yield
    eng.reset_cache()


def chicken(weight=2.0, fat=None, oil_g=None, oil_ml=None, health="HEALTHY", method="legacy_visual", **kw):
    return {"effective_weight": weight, "estimated_fat_g": fat, "estimated_oil_g": oil_g, "effective_oil_ml": oil_ml,
            "screening_status": health, "weight_method": method, "assessable": True, **kw}


def full(w):
    e = eng.estimate_fat_oil(w, weight_source="legacy_visual")
    return chicken(w, e["estimated_fat_g"], e["estimated_oil_g"], e["estimated_oil_ml"])


# --------------------------------------------------------------------------------- range selection and boundaries
BOUNDARY = [0.8, 0.9, 1.0, 1.2, 1.4, 1.5, 1.59, 1.6, 1.9, 2.0, 2.1, 2.49, 2.5, 2.51, 2.8, 3.0, 3.4]


@pytest.mark.parametrize("w", BOUNDARY)
def test_every_supported_weight_gets_fat_oil_volume_and_a_valid_yield(w):
    r = eng.estimate_fat_oil(w, weight_source="legacy_visual")
    assert r["status"] == "OK"
    assert 0 <= r["estimated_oil_g"] <= r["estimated_fat_g"] <= r["processed_weight_kg"] * 1000
    assert r["estimated_oil_ml"] == pytest.approx(r["estimated_oil_g"] / 0.91)
    assert 0 <= r["individual_yield_estimate_pct"] <= 100
    expected = "linear" if 1.6 <= r["processed_weight_kg"] <= 2.5 else "allometric"
    assert r["regression_form"] == expected and r["is_extrapolated"] == (expected == "allometric")
    assert r["experimental"] is True or expected == "linear"        # extrapolation is always labelled experimental


@pytest.mark.parametrize("w", [0.5, 0.79, 3.5, 3.9, 4.0])
def test_a_weight_outside_every_supported_range_is_withheld_with_a_specific_reason_never_invented(w):
    r = eng.estimate_fat_oil(w, weight_source="legacy_visual")
    assert r["status"] == "OUT_OF_EXPERIMENTAL_RANGE" and r["reason"] == "OIL_OUT_OF_EXPERIMENTAL_RANGE"
    assert r["estimated_fat_g"] is None and r["estimated_oil_g"] is None and r["estimated_oil_ml"] is None


def test_the_documented_coefficients_are_the_ones_in_the_repository():
    m = eng.load_models()
    assert m["fat"]["coefficients"]["live_weight_kg"] == pytest.approx(117.57009346, abs=1e-6)
    assert m["fat"]["intercept"] == pytest.approx(-54.69158879, abs=1e-6)
    assert m["oil"]["coefficients"]["live_weight_kg"] == pytest.approx(71.58878505, abs=1e-6)
    assert m["oil"]["intercept"] == pytest.approx(-79.00934579, abs=1e-6)
    assert (m["allo_fat"]["coefficients"]["a"], m["allo_fat"]["coefficients"]["b"]) == pytest.approx((73.31501682, 1.29344294), abs=1e-6)
    assert (m["allo_oil"]["coefficients"]["a"], m["allo_oil"]["coefficients"]["b"]) == pytest.approx((12.89867792, 2.27147535), abs=1e-6)
    assert m["oil"]["research_density_g_per_ml"] == 0.91


def test_the_reported_1_5_kg_and_1_4_kg_missing_fat_oil_is_the_range_gate_and_rollback_restores_it(monkeypatch):
    """The developer's incomplete scan: 1.6 kg had fat+oil while 1.5 and 1.4 kg had none. Cause: the 1.6-2.5 kg gate."""
    for w in (1.4, 1.5):
        assert eng.estimate_fat_oil(w, weight_source="legacy_visual")["status"] == "OK"
    monkeypatch.setenv(FLAG, "false")                                    # rollback switch
    for w in (1.4, 1.5):
        r = eng.estimate_fat_oil(w, weight_source="legacy_visual")
        assert r["status"] == "OUT_OF_SUPPORTED_RANGE" and r["estimated_fat_g"] is None
    assert eng.estimate_fat_oil(1.6, weight_source="legacy_visual")["status"] == "OK"


def test_the_discontinuity_at_the_range_boundary_is_reported_not_smoothed():
    lo_edge = eng.estimate_fat_oil(1.5)          # allometric
    hi_edge = eng.estimate_fat_oil(1.6)          # linear
    assert lo_edge["regression_form"] == "allometric" and hi_edge["regression_form"] == "linear"
    assert hi_edge["estimated_fat_g"] != lo_edge["estimated_fat_g"]                   # nothing is blended or forced equal
    gap = hi_edge["estimated_oil_g"] - lo_edge["estimated_oil_g"]
    assert 0 < gap < 10                                                                # documented: a few grams over 0.1 kg


def test_display_truncation_never_feeds_the_regression_a_rounded_up_weight():
    assert eng.estimate_fat_oil(1.59)["processed_weight_kg"] == 1.5 and eng.estimate_fat_oil(2.51)["processed_weight_kg"] == 2.5
    assert eng.estimate_fat_oil(1.59)["raw_weight_kg"] == 1.59                         # internal precision is preserved


# --------------------------------------------------------------------------------- local calculation vs providers
def _no_network(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("a local regression must never open a network connection")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.mark.parametrize("w", [1.4, 1.9, 2.4, 3.0])
def test_fat_and_oil_are_computed_with_every_ai_provider_unavailable(monkeypatch, w):
    _no_network(monkeypatch)
    for var in ("GEMINI_API_KEY", "OPENROUTER_API_KEY", "GROQ_API_KEY", "CLOUDFLARE_API_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    from services.oil_estimator import estimate_oil
    r = estimate_oil(w, None, weight_source="legacy_visual")
    assert r["estimated_fat_g"] is not None and r["estimated_oil_g"] is not None and r["estimated_oil_ml"] is not None


def test_an_open_circuit_breaker_for_every_provider_does_not_touch_the_local_regression(monkeypatch):
    from ai.resilience import breaker
    _no_network(monkeypatch)
    for name in ("gemini", "openrouter", "groq", "cloudflare"):
        for _ in range(10):
            try:
                breaker.record_failure(name)
            except Exception:                       # signature differences must not hide the real assertion below
                break
    assert eng.estimate_fat_oil(1.4, weight_source="legacy_visual")["status"] == "OK"


# --------------------------------------------------------------------------------- completeness classification
def test_a_complete_chicken_is_complete_and_has_no_action():
    a = AC.assess_chicken(full(2.0))
    assert a["state"] == AC.COMPLETE and a["complete"] and a["missing"] == [] and a["action"] is None


def test_weight_without_fat_or_oil_is_recoverable_locally_when_the_regression_applies():
    a = AC.assess_chicken(chicken(1.4))
    assert a["state"] == AC.RECOVER_LOCALLY and a["recoverable_locally"] and a["missing"] == ["fat", "oil"]


def test_weight_outside_every_range_is_blocked_unsupported_and_keeps_its_weight():
    c = chicken(3.8, oil_status={"reasons": [{"code": "OIL_OUT_OF_EXPERIMENTAL_RANGE"}]})
    a = AC.assess_chicken(c)
    assert a["state"] == AC.BLOCKED_UNSUPPORTED and a["has"]["weight"] and not a["complete"]
    assert "supported" in a["action"]


def test_no_weight_from_a_capture_problem_asks_for_a_clearer_view():
    c = chicken(None, assessable=True, weight_status={"reasons": [{"code": "TOO_FAR"}]})
    assert AC.assess_chicken(c)["state"] == AC.NEEDS_CLEARER_VIEW


def test_no_weight_because_the_provider_was_down_is_not_blamed_on_the_photo():
    c = chicken(None, assessable=False, assessment_trace={"reason_codes": ["VISION_PROVIDER_UNAVAILABLE"]})
    a = AC.assess_chicken(c)
    assert a["state"] == AC.PROVIDER_UNAVAILABLE and a["has"]["health"] is False       # an outage is never a Healthy result


def test_zero_and_nonfinite_values_are_not_treated_as_present():
    assert AC.has_weight({"effective_weight": 0}) is False and AC.has_weight({"effective_weight": float("nan")}) is False
    assert AC.has_weight({"effective_weight": True}) is False
    assert AC.has_fat({"estimated_fat_g": None}) is False and AC.has_fat({"estimated_fat_g": 0.0}) is True


def test_summary_never_counts_missing_as_zero_and_never_calls_a_partial_scan_complete():
    chickens = [full(2.0), full(1.4), chicken(1.5), chicken(None, assessable=False)]
    s = AC.summarize(chickens, skipped=[{"validation_status": "ASSESSMENT_ERROR"}])
    assert s["verified_chickens"] == 5 and s["weight"] == 3 and s["fat"] == 2 and s["oil"] == 2
    assert s["complete_measurements"] == 2 and s["all_complete"] is False
    assert s["coverage_pct"]["weight"] == 60.0 and s["coverage_pct"]["complete_measurements"] == 40.0
    assert len(s["needs_attention"]) == 3                                              # incomplete chickens + the skipped one


def test_a_fully_complete_scan_is_reported_complete():
    s = AC.summarize([full(w) for w in (1.4, 1.8, 2.0, 2.4, 3.0, 1.0)])
    assert s["all_complete"] is True and s["coverage_pct"]["complete_assessments"] == 100.0


def test_an_empty_scan_is_not_complete():
    s = AC.summarize([])
    assert s["all_complete"] is False and s["coverage_pct"]["weight"] is None


# --------------------------------------------------------------------------------- perspective evidence
def seg(frac, depth, reliable=True):
    return json.dumps({"reliable": reliable, "mask_area_fraction": frac, "touches_edge": [],
                       "depth": {"available": True, "median_relative_depth": depth, "relative_depth_spread": 0.1} if depth is not None
                       else {"available": False}})


def ch(i, frac, depth, marker=None, reliable=True):
    return SimpleNamespace(id=i, mask_features=seg(frac, depth, reliable), scale_px_per_cm=marker)


def test_same_apparent_size_at_different_relative_depths_is_flagged_but_no_weight_is_changed():
    out = PE.analyse([ch(1, 0.10, 0.80), ch(2, 0.10, 0.30)])
    assert out["adjusts_weight"] is False and out["metric_depth"] is False
    assert out["ambiguous_pairs"] == [{"nearer_chicken_id": 1, "farther_chicken_id": 2, "area_ratio": 1.0, "relative_depth_gap": 0.5}]
    assert out["depth_order_nearest_first"] == [1, 2] and out["notes"]
    assert "relative_depth_is_not_distance" in out["limitations"]


def test_depth_is_per_chicken_not_one_scene_value():
    out = PE.analyse([ch(1, 0.10, 0.9), ch(2, 0.12, 0.5), ch(3, 0.08, 0.2)])
    assert [r["relative_depth"] for r in out["chickens"]] == [0.9, 0.5, 0.2]


def test_similar_depth_or_different_size_is_not_ambiguous():
    assert PE.analyse([ch(1, 0.10, 0.50), ch(2, 0.10, 0.55)])["ambiguous_pairs"] == []        # depth gap within noise
    assert PE.analyse([ch(1, 0.20, 0.80), ch(2, 0.08, 0.30)])["ambiguous_pairs"] == []        # sizes already differ


def test_unreliable_outline_or_missing_depth_is_excluded_not_guessed():
    out = PE.analyse([ch(1, 0.10, 0.8, reliable=False), ch(2, 0.10, None), ch(3, 0.10, 0.3)])
    assert out["ambiguous_pairs"] == [] and out["depth_order_nearest_first"] == [3]
    assert out["chickens"][0]["relative_depth"] is None and out["chickens"][1]["relative_depth"] is None


def test_a_marker_is_never_presented_as_the_scale_for_every_chicken():
    out = PE.analyse([ch(1, 0.1, 0.8, marker=12.0), ch(2, 0.1, 0.8)])
    assert any("only to the surface" in n for n in out["notes"])
    assert out["chickens"][0]["marker_scale"] is True and out["chickens"][1]["marker_scale"] is False


# --------------------------------------------------------------------------------- six chickens through the real service
def _scan(tmp_path, monkeypatch, weights, fail=()):
    from database.base import Base
    from models.scan_session import ScanSession, ScanType
    from models.user import User  # noqa: F401
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    monkeypatch.setattr("utils.image_storage.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("services.ai_prediction_service.UPLOAD_DIR", str(tmp_path))
    regions = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
    base = {"chicken_visible": True, "image_quality": {"usable": True}, "regions": {r: "VISIBLE" for r in regions}, "observations": []}

    calls = {"n": 0}
    meta = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}

    def observe(crops, notes=None):
        calls["n"] += 1
        if calls["n"] > 1:                      # the bounded retry of the missing chicken fails too (a persistent failure)
            return [None] * len(crops), meta
        return [None if i in fail else {**base, "visual_weight_kg": weights[i]} for i in range(len(crops))], \
            {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    monkeypatch.setattr("services.ai_prediction_service.get_disease_insights_batch", lambda items: [
        {"estimated_weight": 0, "estimated_oil_ml": 0, "weight_confidence": 0, "market_ready": False, "tips": "t"} for _ in items])
    monkeypatch.setattr("utils.scale_reader.read_scale", lambda b: None)
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    db = Session(engine)
    db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
    db.commit()
    return db


def _run(db, n, monkeypatch):
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    from test_scan_validation_integration import _det, _result, photo
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: _result([_det(i + 1) for i in range(n)], mode="multiple"))
    DetectionService.detect_and_count(db, 1, photo(), "SIDE", "multiple")
    return AIPredictionService.predict(db, 1, "SIDE")


def test_six_chickens_with_different_weights_are_assessed_independently_with_complete_fat_and_oil(tmp_path, monkeypatch):
    weights = [1.0, 1.4, 1.9, 2.0, 2.5, 3.0]
    db = _scan(tmp_path, monkeypatch, weights)
    out = _run(db, 6, monkeypatch)
    rows = out["chickens"]
    assert len(rows) == 6 and len({r["detected_chicken_id"] for r in rows}) == 6
    for r, w in zip(rows, weights):
        assert r["effective_weight"] == w and r["estimated_fat_g"] is not None and r["estimated_oil_g"] is not None
        assert r["estimated_fat_g"] == pytest.approx(eng.estimate_fat_oil(w)["estimated_fat_g"])   # THIS chicken's own weight
        assert r["assessment_completeness"]["state"] == AC.COMPLETE
    cov = out["assessment_coverage"]
    assert cov["all_complete"] and cov["coverage_pct"]["complete_measurements"] == 100.0
    assert "perspective" in out and out["perspective"]["adjusts_weight"] is False


def test_one_chicken_without_an_answer_does_not_remove_or_change_the_others(tmp_path, monkeypatch):
    weights = [1.4, 2.0, 1.5, 1.9]
    db = _scan(tmp_path, monkeypatch, weights, fail={2})
    out = _run(db, 4, monkeypatch)
    rows = out["chickens"]
    assert len(rows) == 4                                                              # nobody silently discarded
    assert [r["effective_weight"] for r in rows] == [1.4, 2.0, None, 1.9]              # no average or default for the gap
    assert rows[2]["estimated_fat_g"] is None and rows[2]["assessment_completeness"]["complete"] is False
    assert all(rows[i]["assessment_completeness"]["state"] == AC.COMPLETE for i in (0, 1, 3))
    cov = out["assessment_coverage"]
    assert cov["all_complete"] is False and cov["weight"] == 3 and cov["verified_chickens"] == 4


def test_an_unsupported_weight_keeps_its_weight_and_withholds_fat_oil_with_a_reason(tmp_path, monkeypatch):
    db = _scan(tmp_path, monkeypatch, [3.8, 2.0])
    rows = _run(db, 2, monkeypatch)["chickens"]
    assert rows[0]["effective_weight"] == 3.8 and rows[0]["estimated_fat_g"] is None and rows[0]["estimated_oil_g"] is None
    assert rows[0]["assessment_completeness"]["state"] == AC.BLOCKED_UNSUPPORTED
    assert rows[1]["assessment_completeness"]["state"] == AC.COMPLETE


# --------------------------------------------------------------------------------- recovery of saved partial records
def test_local_recovery_updates_the_existing_row_once_and_creates_nothing(tmp_path, monkeypatch):
    from models.ai_prediction import AIPrediction
    from models.detected_chicken import DetectedChicken
    db = _scan(tmp_path, monkeypatch, [1.4, 2.0])
    out = _run(db, 2, monkeypatch)
    preds = db.query(AIPrediction).order_by(AIPrediction.id).all()
    ids_before = [p.id for p in preds]
    for p in preds:                                   # simulate a scan saved when the 1.6-2.5 kg gate hid fat/oil
        p.estimated_fat_g = p.estimated_oil_g = p.estimated_oil_ml = p.fat_oil_estimate = None
    db.commit()
    counts = (db.query(AIPrediction).count(), db.query(DetectedChicken).count())
    first = AC.recover_missing_fat_oil(db, 1)
    assert first["recovered"] == 2 and first["unsupported"] == 0
    assert (db.query(AIPrediction).count(), db.query(DetectedChicken).count()) == counts
    assert [p.id for p in db.query(AIPrediction).order_by(AIPrediction.id)] == ids_before
    fats = [p.estimated_fat_g for p in db.query(AIPrediction).order_by(AIPrediction.id)]
    assert fats[0] == pytest.approx(eng.estimate_fat_oil(1.4)["estimated_fat_g"])
    assert fats[1] == pytest.approx(eng.estimate_fat_oil(2.0)["estimated_fat_g"])
    assert AC.recover_missing_fat_oil(db, 1)["examined"] == 0                          # idempotent: nothing left to do
    assert out["chickens"][0]["detected_chicken_id"] != out["chickens"][1]["detected_chicken_id"]
