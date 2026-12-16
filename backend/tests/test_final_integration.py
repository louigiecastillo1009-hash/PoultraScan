"""Normal scan entry point (DetectionService -> AIPredictionService.predict) with the application's REAL default configuration.

Software and arithmetic correctness only (synthetic inputs, stubbed vision call, sockets blocked). Nothing here measures
biological accuracy or perspective accuracy.
"""
import json
import socket
from types import SimpleNamespace

import pytest
from test_enhanced_scan import seg as _seg
from test_scan_validation_integration import _det, _result, photo

from services import assessment_completeness as AC
from services import fat_oil_engine as eng
from services import perspective_evidence as PE

REGIONS = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
META = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}
WEIGHTS = [1.4, 1.5, 1.9, 2.0, 2.3, 2.6]


def _make_db(tmp_path, monkeypatch, weights, notes_seen=None):
    from database.base import Base
    from models.scan_session import ScanSession, ScanType
    from models.user import User  # noqa: F401
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    monkeypatch.setattr("utils.image_storage.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("services.ai_prediction_service.UPLOAD_DIR", str(tmp_path))
    base = {"chicken_visible": True, "image_quality": {"usable": True}, "regions": {r: "VISIBLE" for r in REGIONS}, "observations": []}

    def observe(crops, notes=None):
        if notes_seen is not None:
            notes_seen.append(list(notes or []))
        return [{**base, "visual_weight_kg": weights[i]} for i in range(len(crops))], dict(META)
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


def _scan(db, monkeypatch, dets):
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: _result(dets, mode="multiple"))
    DetectionService.detect_and_count(db, 1, photo(), "SIDE", "multiple")
    return AIPredictionService.predict(db, 1, "SIDE")


def _block_network(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("network access attempted")
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)


@pytest.mark.app_default_config
def test_the_real_default_configuration_has_extrapolation_on():
    import os
    assert "ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION" not in os.environ
    assert eng.extrapolation_enabled() is True


@pytest.mark.app_default_config
def test_six_chickens_produce_all_18_measurements_with_a_provider_outage_and_no_network(tmp_path, monkeypatch):
    from models.ai_prediction import AIPrediction
    db = _make_db(tmp_path, monkeypatch, WEIGHTS)

    def review_down(*a, **k):
        raise RuntimeError("429 Too Many Requests")           # every health-review provider is exhausted
    monkeypatch.setattr("services.ai_prediction_service.review_screenings", review_down)
    _block_network(monkeypatch)
    out = _scan(db, monkeypatch, [_det(i + 1) for i in range(6)])
    rows = out["chickens"]
    assert len(rows) == 6 and len({r["detected_chicken_id"] for r in rows}) == 6
    values = 0
    for r, w in zip(rows, WEIGHTS):
        assert r["effective_weight"] == w
        exp = eng.estimate_fat_oil(w)
        assert r["estimated_fat_g"] == pytest.approx(exp["estimated_fat_g"])
        assert r["estimated_oil_g"] == pytest.approx(exp["estimated_oil_g"])
        assert r["effective_oil_ml"] == pytest.approx(exp["estimated_oil_ml"])
        values += sum(v is not None for v in (r["effective_weight"], r["estimated_fat_g"], r["effective_oil_ml"]))
        extrapolated = not (1.6 <= exp["processed_weight_kg"] <= 2.5)
        assert r["fat_oil"]["regression_form"] == ("allometric" if extrapolated else "linear")
        assert r["fat_oil"]["is_extrapolated"] is extrapolated and r["fat_oil"]["model_status"] == "experimental"
        assert r["assessment_completeness"]["state"] == AC.COMPLETE
    assert values == 18
    cov = out["assessment_coverage"]
    assert cov["all_complete"] and cov["fat"] == 6 and cov["oil"] == 6 and cov["weight"] == 6
    assert out["total_weight"] == pytest.approx(sum(WEIGHTS), abs=0.01)
    saved = db.query(AIPrediction).all()
    assert len(saved) == 6 and all(p.estimated_fat_g is not None and p.estimated_oil_g is not None for p in saved)


@pytest.mark.app_default_config
def test_recovery_runs_automatically_in_a_normal_scan_and_repairs_an_omitted_calculation(tmp_path, monkeypatch):
    """Simulate the software omission: the first fat/oil calculation of every chicken is lost. Nobody calls recovery."""
    from models.ai_prediction import AIPrediction
    db = _make_db(tmp_path, monkeypatch, [1.4, 2.0, 3.0])
    lost = {"n": 0}

    def lossy(w, *a, **k):
        lost["n"] += 1
        return eng._unavailable("MODEL_UNAVAILABLE", "OIL_MODEL_UNAVAILABLE", k.get("weight_source"))
    monkeypatch.setattr("services.ai_prediction_service.estimate_oil", lossy)
    calls = []
    real_recover = AC.recover_results
    monkeypatch.setattr(AC, "recover_results", lambda db_, ch: calls.append(len(ch)) or real_recover(db_, ch))
    out = _scan(db, monkeypatch, [_det(i + 1) for i in range(3)])
    assert lost["n"] >= 3 and calls == [3]                                  # the scan itself invoked recovery, once
    for r in out["chickens"]:
        assert r["estimated_fat_g"] is not None and r["effective_oil_ml"] is not None
        assert r["assessment_completeness"]["state"] == AC.COMPLETE and r["assessment_completeness"]["recovered_automatically"]
        assert r["fat_oil"]["status"] == "OK"
    rows = db.query(AIPrediction).order_by(AIPrediction.id).all()
    assert len(rows) == 3 and all(p.estimated_fat_g is not None and p.fat_oil_estimate for p in rows)
    assert json.loads(rows[0].fat_oil_estimate)["is_extrapolated"] is True
    assert out["total_oil_ml"] == pytest.approx(sum(r["effective_oil_ml"] for r in out["chickens"]), abs=0.01)
    assert out["assessment_coverage"]["all_complete"]


@pytest.mark.app_default_config
def test_an_unsupported_weight_is_not_recovered_or_invented(tmp_path, monkeypatch):
    db = _make_db(tmp_path, monkeypatch, [3.8, 2.0])
    out = _scan(db, monkeypatch, [_det(1), _det(2)])
    a, b = out["chickens"]
    assert a["estimated_fat_g"] is None and a["assessment_completeness"]["state"] == AC.BLOCKED_UNSUPPORTED
    assert "recovered_automatically" not in a["assessment_completeness"]
    assert b["assessment_completeness"]["complete"] and not out["assessment_coverage"]["all_complete"]


def _with_depth(i, frac, depth):
    d = _det(i)
    s = _seg(frac=frac)
    s["depth"] = {"available": True, "median_relative_depth": depth, "relative_depth_spread": 0.1,
                  "foreground_background_separation": 0.3}
    d["segmentation"] = s
    d["box_norm"] = {"x": 0.1 * i, "y": 0.1, "width": 0.1, "height": 0.2}
    return d


def _fake(i, frac, depth):
    return SimpleNamespace(id=i, mask_features=json.dumps(_with_depth(1, frac, depth)["segmentation"]), scale_px_per_cm=None)


def test_each_chicken_gets_its_own_depth_position_and_no_distance_is_claimed():
    n = PE.context_notes([_fake(7, 0.10, 0.85), _fake(9, 0.10, 0.30), SimpleNamespace(id=11, mask_features=None, scale_px_per_cm=None)])
    assert "position 1 of 2" in n[0] and "position 2 of 2" in n[1] and n[2] is None
    assert "same size at a different relative depth" in n[0] and "same size at a different relative depth" in n[1]
    text = " ".join(x for x in n if x).lower()
    assert "metre" not in text and "centimet" not in text and "heavier" not in text


@pytest.mark.parametrize("flag,expected", [("true", True), ("false", False)])
def test_depth_context_reaches_the_weight_request_only_with_the_experimental_flag(tmp_path, monkeypatch, flag, expected):
    monkeypatch.setenv("SCAN_DEPTH_CONTEXT_NOTES", flag)
    seen = []
    db = _make_db(tmp_path, monkeypatch, [1.6, 2.2], notes_seen=seen)
    out = _scan(db, monkeypatch, [_with_depth(1, 0.10, 0.85), _with_depth(2, 0.10, 0.30)])
    sent = " ".join(n for batch in seen for n in batch if n)
    assert ("depth context" in sent) is expected
    assert [r["effective_weight"] for r in out["chickens"]] == [1.6, 2.2]       # context changes the request, never a value
