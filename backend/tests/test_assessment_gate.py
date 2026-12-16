"""Final assessment completeness gate (Stage B): mocked providers only, real predict() flow and database."""
import asyncio

import pytest

from models.scan_session import ScanSession, ScanStatus
from models.scan_summary import ScanSummary
from services import assessment_gate as gate
from services.assessment_gate import AssessmentRejected
from test_scan_validation_integration import REGIONS, _GOOD_OBS, _scan, env  # noqa: F401  (env is a fixture)

META = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}


import models.research_sample  # noqa: E402,F401  (registers the table for the fixture's create_all)


@pytest.fixture(autouse=True)
def gate_on(monkeypatch):
    monkeypatch.setenv("SCAN_COMPLETENESS_GATE", "true")
    monkeypatch.setenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "true")   # as in production: 0.9 kg gets fat/oil (experimental)


def _with(weight=None, **extra):
    return {**_GOOD_OBS, "visual_weight_kg": weight, **extra}


def _observer(monkeypatch, per_call):
    """per_call: list of callables/lists answering successive requests; the last one repeats."""
    calls = []

    def observe(crops, notes=None):
        calls.append(len(crops))
        step = per_call[min(len(calls) - 1, len(per_call) - 1)]
        out = step(len(crops)) if callable(step) else step
        assert len(out) == len(crops)
        return out, dict(META)
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    return calls


def _session(db):
    db.expire_all()
    return db.query(ScanSession).filter(ScanSession.id == 1).one()


def _summaries(db):
    return db.query(ScanSummary).filter(ScanSummary.scan_session_id == 1).count()


def test_complete_single_chicken_succeeds_and_is_saved(env, monkeypatch):            # latest successful photo (0.9 kg, 63 g, 11 mL)
    db, _ = env
    _observer(monkeypatch, [[_with(0.9)]])
    result = _scan(db, monkeypatch, 1)
    c = result["chickens"][0]
    assert c["effective_weight"] == 0.9 and c["estimated_fat_g"] and c["effective_oil_ml"] and c["market_status"]
    assert _session(db).status == ScanStatus.COMPLETED and _summaries(db) == 1


def test_a_chicken_with_no_weight_anywhere_is_rejected_not_saved_with_not_available(env, monkeypatch):   # the earlier unavailable photo
    db, _ = env
    calls = _observer(monkeypatch, [[_with(None)]])
    with pytest.raises(AssessmentRejected) as err:
        _scan(db, monkeypatch, 1)
    assert err.value.code == "ASSESSMENT_INCOMPLETE" and err.value.status_code == 422
    assert calls == [1, 1]                                  # the scan + exactly ONE bounded weight fallback, never a loop
    assert _session(db).status == ScanStatus.FAILED and _summaries(db) == 0


def test_weight_recovered_by_the_bounded_wide_view_fallback_completes_the_scan(env, monkeypatch):
    db, _ = env
    calls = _observer(monkeypatch, [[_with(None)], [_with(1.8)]])
    result = _scan(db, monkeypatch, 1)
    assert calls == [1, 1] and result["chickens"][0]["effective_weight"] == 1.8
    assert _session(db).status == ScanStatus.COMPLETED and _summaries(db) == 1


def test_multi_chicken_with_one_unresolved_rejects_the_whole_scan_instead_of_dropping_it(env, monkeypatch):
    db, _ = env
    _observer(monkeypatch, [[_with(1.8), _with(None)]])
    with pytest.raises(AssessmentRejected):
        _scan(db, monkeypatch, 2)
    assert _summaries(db) == 0 and _session(db).status != ScanStatus.COMPLETED


def test_multi_chicken_all_complete_succeeds(env, monkeypatch):
    db, _ = env
    _observer(monkeypatch, [[_with(1.8), _with(2.1)]])
    result = _scan(db, monkeypatch, 2)
    assert len(result["chickens"]) == 2 and _summaries(db) == 1


def test_a_provider_failure_is_a_retryable_system_error_and_the_same_photo_can_be_retried(env, monkeypatch):
    db, _ = env
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops, notes=None: ([None] * len(crops), {**META, "failed": True}))
    with pytest.raises(AssessmentRejected) as err:
        _scan(db, monkeypatch, 1)
    assert err.value.code == "SERVICE_UNAVAILABLE" and err.value.status_code == 503 and err.value.payload["retryable"]
    assert _session(db).status != ScanStatus.FAILED and _summaries(db) == 0       # the same photo may be analysed again
    _observer(monkeypatch, [[_with(1.8)]])
    from services.ai_prediction_service import AIPredictionService
    result = AIPredictionService.predict(db, 1, "FRONT")                          # retry, same stored photo, no new upload
    assert result["chickens"][0]["effective_weight"] == 1.8 and _summaries(db) == 1
    assert _session(db).status == ScanStatus.COMPLETED


def test_healthy_underweight_chicken_is_not_rejected(env, monkeypatch):
    db, _ = env
    _observer(monkeypatch, [[_with(0.9)]])
    c = _scan(db, monkeypatch, 1)["chickens"][0]
    assert c["market_status"] and not c["market_ready"]                         # underweight = a result, not a failure


def test_visible_health_concern_is_a_result_not_a_rejection(env, monkeypatch):
    db, _ = env
    sick = _with(1.8, observations=[{"region": "eyes", "symptom": "EYE_DISCHARGE", "status": "OBSERVED", "evidence": "seen"}])
    _observer(monkeypatch, [[sick]])
    result = _scan(db, monkeypatch, 1)
    assert result["chickens"][0]["effective_weight"] == 1.8 and _summaries(db) == 1


def test_a_rejected_scan_never_enters_the_research_dataset(env, monkeypatch):
    from models.research_sample import ResearchSample
    db, _ = env
    _observer(monkeypatch, [[_with(None)]])
    with pytest.raises(AssessmentRejected):
        _scan(db, monkeypatch, 1)
    assert db.query(ResearchSample).count() == 0


def test_failure_categories_and_farmer_safe_messages():
    base = {"effective_weight": None, "assessable": True, "screening_status": "NO_VISIBLE_ABNORMALITIES"}
    blurry = {**base, "assessment_trace": {"reason_codes": ["BLURRY"]}, "requires_rescan": True}
    hidden = {**base, "assessment_trace": {"reason_codes": ["PARTLY_VISIBLE"]}, "requires_rescan": True}
    far = {**base, "assessment_trace": {"reason_codes": ["TOO_FAR"]}, "requires_rescan": True}
    assert gate.evaluate([blurry])["code"] == "PHOTO_BLURRY"
    assert gate.evaluate([hidden])["code"] == "CHICKEN_PARTIALLY_HIDDEN"
    assert gate.evaluate([far])["code"] == "PHOTO_NOT_SUITABLE"
    assert gate.evaluate([base])["code"] == "ASSESSMENT_INCOMPLETE"
    assert gate.evaluate([], skipped=[{"tracking_id": 1}])["code"] == "SERVICE_UNAVAILABLE"
    for code, (_cat, title, message, actions) in gate.REJECTIONS.items():
        text = f"{title} {message}".lower()
        assert not any(w in text for w in ("model", "provider", "confidence", "gemini", "groq", "openrouter", "quota", "timeout"))
        assert actions


def test_kill_switch_disables_the_gate(monkeypatch):
    monkeypatch.setenv("SCAN_COMPLETENESS_GATE", "false")
    assert gate.evaluate([{"effective_weight": None}])["complete"] is True


def test_http_handler_returns_422_for_image_and_503_for_system_with_the_structured_body():
    from main import assessment_rejected_handler
    image = asyncio.run(assessment_rejected_handler(None, AssessmentRejected("PHOTO_BLURRY")))
    system = asyncio.run(assessment_rejected_handler(None, AssessmentRejected("SERVICE_UNAVAILABLE")))
    assert image.status_code == 422 and system.status_code == 503
    import json
    body = json.loads(system.body)
    assert body["code"] == "SERVICE_UNAVAILABLE" and body["retryable"] is True and body["actions"] == ["retry"]
