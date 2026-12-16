"""Integration: backend-enforced validation, per-chicken eligibility, provenance."""
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import io

from PIL import Image
from utils.gemini_image_counter import ImageQualityError


def photo(width=2400, height=1200):
    out = io.BytesIO()
    Image.new("RGB", (width, height), "gray").save(out, "JPEG")
    return out.getvalue()


def _det(i, status="READY", weight=None):
    valid = status == "READY"
    return {
        "detection_id": i, "confidence": 0.9,
        "bounding_box": {"x": 100.0 * i, "y": 100.0, "width": 90.0, "height": 90.0},
        "validation_status": status, "valid": valid,
        "message": "Ready for analysis." if valid else f"{status} message",
        "features": {"body_length_cm": 30.0 if weight else None, "body_width_cm": 20.0 if weight else None},
        "weight": {"weight_kg": weight, "method": "calibrated_regression" if weight else "unavailable",
                   "model_version": "t1" if weight else None},
        "weight_eligibility": "ELIGIBLE" if weight else ("INELIGIBLE" if not valid else "CALIBRATION_UNAVAILABLE"),
    }


def _result(detections, mode="multiple", accepted=True, quality_ok=True):
    return {
        "mode": mode, "accepted": accepted, "total_detected": len(detections),
        "valid_count": sum(d["valid"] for d in detections),
        "needs_rescan_count": sum(not d["valid"] for d in detections),
        "weight_eligible_count": sum(d["weight_eligibility"] == "ELIGIBLE" for d in detections),
        "detections": detections,
        "calibration": {"available": False},
        "quality": {"ok": quality_ok, "issues": [] if quality_ok else ["BLURRY"]},
        "guidance": {"message": "Hold your camera steady (image is blurry)."},
    }


@pytest.fixture
def env(tmp_path, monkeypatch):
    from database.base import Base
    from models.user import User  # noqa: F401  (register FK targets)
    from models.scan_session import ScanSession, ScanType

    monkeypatch.setattr("utils.image_storage.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("services.ai_prediction_service.UPLOAD_DIR", str(tmp_path))
    classified = []

    def observe(crops):
        classified.append(len(crops))
        obs = {"chicken_visible": True, "image_quality": {"usable": True},
               "regions": {r: "VISIBLE" for r in ["head", "eyes", "comb", "wattles", "beak", "nostrils",
                                                   "feathers", "wings", "skin", "legs", "feet", "posture"]},
               "observations": []}
        return [obs for _ in crops], {"requests": 1, "prompt_tokens": 0, "output_tokens": 0,
                                       "providers": ["mock"], "failed": False}

    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    # A generative-AI guess that must NEVER beat a calibrated value.
    monkeypatch.setattr("services.ai_prediction_service.get_disease_insights_batch", lambda items: [
        {"estimated_weight": 9.9, "estimated_oil_ml": 0, "weight_confidence": 80,
         "market_ready": False, "tips": "t"} for _ in items])
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        db.commit()
        yield db, classified


def test_health_screening_and_weight_eligibility_are_separate(env, monkeypatch):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, classified = env
    monkeypatch.setenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "true")  # AI guess (9.9 kg) must still lose
    dets = [_det(1, weight=1.5), _det(2, "TOO_FAR"), _det(3, weight=2.5), _det(4, "OBSTRUCTED")]
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result(dets))

    out = DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    assert out["total_chickens"] == 4
    assert out["validation"]["valid_count"] == 2 and out["validation"]["needs_rescan_count"] == 2

    result = AIPredictionService.predict(db, 1, "FRONT")
    assert classified == [3]  # TOO_FAR is framed well enough to screen; OBSTRUCTED costs no provider call
    assert result["total_detected"] == 4 and result["analyzed_count"] == 3
    assert result["needs_rescan_count"] == 1
    assert result["aggregate_scope"] == "eligible_only"
    assert [c["validation_status"] for c in result["skipped_chickens"]] == ["OBSTRUCTED"]
    assert result["skipped_chickens"][0]["estimated_weight"] is None
    weights = [c["effective_weight"] for c in result["chickens"]]
    assert weights == [1.5, None, 2.5]  # calibrated beats the AI guess; TOO_FAR gets no weight at all
    assert all(c["health_screening"] is not None for c in result["chickens"])
    assert result["weighed_count"] == 2 and result["total_weight"] == 4.0 and result["average_weight"] == 2.0
    assert result["token_usage"]["failed"] is False


def test_legacy_visual_weight_can_be_switched_off(env, monkeypatch):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, _ = env
    monkeypatch.setenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "false")
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    c = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]
    assert c["effective_weight"] is None and c["estimated_weight"] is None
    assert c["oil"]["method"] == "unavailable" and c["estimated_oil_ml"] is None
    assert c["screening_status"] == "NO_VISIBLE_ABNORMALITIES"


def test_uncalibrated_valid_chicken_keeps_labeled_legacy_estimate_when_enabled(env, monkeypatch):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, _ = env
    monkeypatch.setenv("SCAN_ALLOW_LEGACY_VISUAL_WEIGHT", "true")
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops: ([{"chicken_visible": True, "image_quality": {"usable": True},
                                         "regions": {r: "VISIBLE" for r in ["head", "eyes", "comb", "wattles", "beak",
                                                     "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]},
                                         "observations": [], "visual_weight_kg": 2.1} for _ in crops],
                                        {"requests": 1, "prompt_tokens": 0, "output_tokens": 0,
                                         "providers": ["mock"], "failed": False}))
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    c = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]
    assert c["effective_weight"] == 2.1
    assert c["weight_method"] == "legacy_visual" and c["weight_experimental"] is True
    assert c["weight_verified"] is False
    # oil now comes from the research regression (2.1 kg is inside 1.6-2.5 kg), labelled experimental because the weight is
    assert c["oil"]["method"] == "research_regression" and c["oil"]["validated"] is False
    assert c["oil"]["experimental"] is True and c["oil"]["weight_provenance"] == "experimental_predicted"
    assert c["fat_oil"]["weight_source"] == "legacy_visual" and "individual_yield_estimate_pct" not in c["oil"]


def test_user_scale_weight_beats_calibrated(env, monkeypatch):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    from models.detected_chicken import DetectedChicken
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=1.5)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    db.query(DetectedChicken).update({"measured_weight_kg": 1.8})
    db.commit()
    c = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]
    assert c["effective_weight"] == 1.8 and c["weight_method"] == "user_measured" and c["weight_verified"]


def test_single_mode_rejection_persists_nothing(env, monkeypatch):
    from services.detection_service import DetectionService
    from models.detected_chicken import DetectedChicken
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(1), _det(2)], mode="single", accepted=False))
    monkeypatch.setattr("services.detection_service.rejection_message", lambda r: "2 chickens detected.")
    with pytest.raises(ImageQualityError):
        DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    assert db.query(DetectedChicken).count() == 0


def test_detector_failure_is_503_and_never_bypassed(env, monkeypatch):
    from services.detection_service import DetectionService
    from scan_cv.detector import DetectorUnavailable

    def boom(*_, **__):
        raise DetectorUnavailable("secret internal path /srv/model.pt")

    monkeypatch.setattr("services.detection_service.analyze", boom)
    db, _ = env
    with pytest.raises(HTTPException) as err:
        DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    assert err.value.status_code == 503 and "model.pt" not in err.value.detail


def test_unknown_mode_rejected(env):
    from services.detection_service import DetectionService
    db, _ = env
    with pytest.raises(HTTPException) as err:
        DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="bogus")
    assert err.value.status_code == 400


def test_http_response_contract_keeps_every_new_field(env, monkeypatch):
    """The controller's response model must not silently drop provenance, validation or screening data."""
    from controllers.ai_prediction_controller import AIPredictionController
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(1, weight=1.5), _det(2, "OBSTRUCTED")]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    out = AIPredictionController.predict(1, "FRONT", None, db).model_dump()
    assert out["total_detected"] == 2 and out["analyzed_count"] == 1 and out["needs_rescan_count"] == 1
    assert out["aggregate_scope"] == "eligible_only" and out["skipped_chickens"][0]["validation_status"] == "OBSTRUCTED"
    chicken = out["chickens"][0]
    assert chicken["weight_method"] == "calibrated_regression" and chicken["weight_verified"] is False
    assert chicken["validation_status"] == "READY" and chicken["weight_eligibility"] == "ELIGIBLE"
    assert chicken["screening_status"] == "NO_VISIBLE_ABNORMALITIES"
    assert chicken["health_screening"]["diagnosis_confirmed"] is False
    assert chicken["confidence"] is None and chicken["oil"]["method"] == "unavailable"
    # 1.5 kg is below the research range: oil is withheld with a structured reason, never an assumption
    assert chicken["oil_status"]["reasons"][0]["code"] == "OIL_OUT_OF_RANGE" and chicken["estimated_fat_g"] is None
    # history path returns the same screening data
    hist = AIPredictionController.get_by_session(1, db)[0].model_dump()
    assert hist["health_screening"]["status"] == "NO_VISIBLE_ABNORMALITIES"
    assert hist["weight_method"] == "calibrated_regression"


def test_oil_yield_measurements_round_trip_and_validate(env, monkeypatch):
    import pytest
    from fastapi import HTTPException
    from schemas.ai_prediction_schema import MeasurementSchema
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    from models.detected_chicken import DetectedChicken
    db, _ = env
    monkeypatch.setattr(AIPredictionService, "require_owned_session", staticmethod(lambda *a: None))
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    cid = db.query(DetectedChicken).first().id
    # oil heavier than fat is physically impossible: rejected at the schema
    with pytest.raises(ValueError):
        MeasurementSchema(measured_fat_weight_g=10, measured_oil_weight_g=11)
    # only one of the pair: no yield is invented
    r = AIPredictionService.save_measurements(db, cid, 1, MeasurementSchema(measured_fat_weight_g=100))
    assert r["oil_yield_percent"] is None
    # second request completes the pair: yield is calculated
    r = AIPredictionService.save_measurements(db, cid, 1, MeasurementSchema(measured_oil_weight_g=72.5))
    assert r["oil_yield_percent"] == 72.5
    # a later lone update that makes the stored pair impossible is rejected and rolled back
    with pytest.raises(HTTPException) as err:
        AIPredictionService.save_measurements(db, cid, 1, MeasurementSchema(measured_oil_weight_g=150))
    assert err.value.status_code == 422
    assert db.query(DetectedChicken).first().measured_oil_weight_g == 72.5


# ---- multi-agent review through the real prediction pipeline -------------------

def _ruffled_observation():
    from ai_fakes import raw_obs
    return raw_obs([("feathers", "FEATHERS_RUFFLED", "OBSERVED")])


def test_flagged_chicken_is_reviewed_persisted_and_market_decision_stays_deterministic(env, monkeypatch):
    import ai.agents as agents
    from ai_fakes import Fake, make_orch, verdicts
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, _ = env
    monkeypatch.setenv("SCAN_HEALTH_RECOVERY", "false")   # isolates the review downgrade; the second look after it has its own tests
    meta = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops: ([_ruffled_observation() for _ in crops], dict(meta)))
    groq = Fake("groq", ["g"], verdicts(lambda c, s: "POSSIBLY_NORMAL"))
    orch = make_orch([groq])
    monkeypatch.setattr(agents, "get_orchestrator", lambda: orch)
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=2.0)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")

    result = AIPredictionService.predict(db, 1, "FRONT")
    chicken = result["chickens"][0]
    assert chicken["screening_status"] == "INSUFFICIENT_VISUAL_EVIDENCE"        # inconclusive, not healthy
    assert chicken["health_screening"]["review"]["initial_status"] == "POSSIBLE_VISIBLE_ABNORMALITIES"
    assert chicken["health_screening"]["review"]["adjustments"][0]["action"] == "downgraded_to_uncertain"
    assert chicken["market_status"] == "PENDING_ASSESSMENT" and chicken["market_ready"] is False
    assert chicken["effective_weight"] == 2.0                                   # AI never touched the weight
    assert result["token_usage"]["review"]["requests"] == 1 and len(groq.calls) == 1

    again = AIPredictionService.get_predictions_for_session(db, 1)[0]            # history keeps it
    assert again["health_screening"]["review"]["final_status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert again["market_status"] == "PENDING_ASSESSMENT"


def test_a_crash_in_the_review_layer_never_breaks_the_scan(env, monkeypatch):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, _ = env
    monkeypatch.setattr("services.ai_prediction_service.review_screenings",
                        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=2.0)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    chicken = AIPredictionService.predict(db, 1, "FRONT")["chickens"][0]
    assert chicken["screening_status"] == "NO_VISIBLE_ABNORMALITIES" and chicken["market_ready"] is True


def test_observation_falls_back_to_a_configured_vision_model_but_never_a_text_only_one(monkeypatch):
    import json
    import ai.orchestrator as orchestrator_module
    from ai_fakes import Fake, make_orch, raw_obs
    from utils import health_observation as ho

    def boom(_chunk):
        raise ho.HealthObservationError("gemini down")
    monkeypatch.setattr(ho, "_observe_gemini", boom)
    answer = json.dumps([{**raw_obs(), "image_id": "image_1"}])
    groq = Fake("groq", ["g-text"], lambda *a: answer)                           # no vision model
    cloud = Fake("cloudflare", ["c-text"], lambda *a: answer, vision=["c-vision"])
    monkeypatch.setattr(orchestrator_module, "_instance", make_orch([groq, cloud]))
    monkeypatch.setitem(__import__("sys").modules, "utils.openrouter_vision", None)  # no openrouter module

    results, meta = ho.observe_chickens([b"\xff\xd8crop"])
    assert results[0] is not None and meta["failed"] is False
    assert meta["providers"] == ["cloudflare:c-vision"] and groq.calls == []
    assert cloud.calls[0]["images"]


def test_historical_mistral_scan_records_stay_readable(env, monkeypatch):
    """Scans saved while Mistral was a provider keep their provider/model strings and still load."""
    import json
    import ai.agents as agents
    from ai_fakes import Fake, make_orch, verdicts
    from controllers.ai_prediction_controller import AIPredictionController
    from models.ai_prediction import AIPrediction
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    db, _ = env
    meta = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}
    monkeypatch.setattr("services.ai_prediction_service.observe_chickens",
                        lambda crops: ([_ruffled_observation() for _ in crops], dict(meta)))
    orch = make_orch([Fake("groq", ["g"], verdicts(lambda c, s: "SUPPORTED"))])
    monkeypatch.setattr(agents, "get_orchestrator", lambda: orch)
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(1, weight=2.0)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="single")
    AIPredictionService.predict(db, 1, "FRONT")

    row = db.query(AIPrediction).first()
    data = json.loads(row.health_screening)
    data["review"]["stages"].append({"stage": "evidence_verification", "outcome": "completed",
                                     "provider": "mistral", "model": "mistral-small-2603"})
    row.health_screening = json.dumps(data)
    db.commit()

    history = AIPredictionController.get_by_session(1, db)[0].model_dump()
    stages = history["health_screening"]["review"]["stages"]
    assert {"provider": "mistral", "model": "mistral-small-2603", "stage": "evidence_verification",
            "outcome": "completed"} in stages
    assert history["market_status"] == "PENDING_HEALTH_REVIEW"       # readiness still computed


def test_a_failure_while_saving_one_chicken_keeps_the_others_and_leaves_no_partial_rows(env, monkeypatch):
    from models.ai_prediction import AIPrediction
    from models.chicken_image import ChickenImage
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(1, weight=1.5), _det(2, weight=2.0), _det(3, weight=2.5)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    real, calls = AIPredictionService._save_image_to_disk, []

    def flaky(image_bytes):
        calls.append(1)
        if len(calls) == 2:
            raise OSError("disk full")
        return real(image_bytes)
    monkeypatch.setattr(AIPredictionService, "_save_image_to_disk", staticmethod(flaky))
    partial = AIPredictionService.predict(db, 1, "FRONT")            # chicken 2 fails alone; 1 and 3 are kept
    assert [c["effective_weight"] for c in partial["chickens"]] == [1.5, 2.5]
    assert [s["validation_status"] for s in partial["skipped_chickens"]] == ["ASSESSMENT_ERROR"]
    assert partial["skipped_chickens"][0]["reason_code"] == "ASSESSMENT_FAILED"
    assert db.query(AIPrediction).count() == 2 and db.query(ChickenImage).count() == 2   # no half-saved chicken 2

    monkeypatch.setattr(AIPredictionService, "_save_image_to_disk", staticmethod(real))
    ok = AIPredictionService.predict(db, 1, "FRONT")                 # a retry completes the missing chicken, no duplicates
    assert ok["total_chickens"] == 3 and db.query(AIPrediction).count() == 3


def test_scan_reports_real_stage_timings_and_decodes_each_photo_once(env, monkeypatch):
    import services.ai_prediction_service as svc
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(i, weight=2.0) for i in range(1, 5)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    decodes = []
    real = svc.decode_photo
    monkeypatch.setattr(svc, "decode_photo", lambda b: decodes.append(1) or real(b))
    result = svc.AIPredictionService.predict(db, 1, "FRONT")
    assert len(decodes) == 1                                  # 4 chickens, one source photo, one decode
    timings = result["token_usage"]["timings_ms"]
    assert {"crop_ms", "observation_ms", "review_ms", "persist_ms", "total_ms"} <= set(timings)
    assert all(isinstance(v, int) and v >= 0 for v in timings.values())


def test_validated_boxes_are_stored_and_returned_as_centre_boxes_and_the_crop_hits_the_bird(env, monkeypatch):
    """Regression: the validator's top-left x/y used to be saved as if it were the centre, so every
    overlay and every crop sent to the health analysis was shifted by half a box."""
    from models.detected_chicken import DetectedChicken
    from services.detection_service import DetectionService
    db, _ = env
    # Red image with ONE blue chicken-sized patch at x 1200-1500, y 400-700 (top-left 1200,400, 300x300).
    img = Image.new("RGB", (2400, 1200), "red")
    img.paste("blue", (1200, 400, 1500, 700))
    out = io.BytesIO()
    img.save(out, "JPEG")
    det = _det(1, weight=2.0)
    det["bounding_box"] = {"x": 1200.0, "y": 400.0, "width": 300.0, "height": 300.0}      # validator: top-left
    det["box_norm"] = {"x": 0.5, "y": 400 / 1200, "width": 0.125, "height": 0.25}
    result = _result([det], mode="single")
    result["image_width"], result["image_height"] = 2400, 1200
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: result)

    response = DetectionService.detect_and_count(db, 1, out.getvalue(), "FRONT", mode="single")
    box = response["detections"][0]["bounding_box"]
    assert (box["x"], box["y"], box["width"], box["height"]) == (1350.0, 550.0, 300.0, 300.0)   # centre
    assert response["detections"][0]["box_norm"]["x"] == 0.5 and response["image_width"] == 2400
    assert response["box_format"] == "center_xywh_pixels"

    row = db.query(DetectedChicken).first()
    from utils.image_cropper import crop_chicken_image
    crop = Image.open(io.BytesIO(crop_chicken_image(out.getvalue(), row.bounding_box_x, row.bounding_box_y,
                                                    row.bounding_box_width, row.bounding_box_height)))
    centre = crop.getpixel((crop.width // 2, crop.height // 2))
    assert centre[2] > 200 and centre[0] < 40            # the centre of the crop is the blue bird


def test_resubmitting_a_completed_scan_is_idempotent_no_duplicates_and_no_new_provider_cost(env, monkeypatch):
    from models.ai_prediction import AIPrediction
    from models.chicken_image import ChickenImage
    from models.detected_chicken import DetectedChicken
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, classified = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(1, weight=1.5), _det(2, weight=2.0), _det(3, weight=2.5)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    first = AIPredictionService.predict(db, 1, "FRONT")
    calls_after_first = len(classified)
    second = AIPredictionService.predict(db, 1, "FRONT")               # e.g. a double tap or a client retry
    assert len(classified) == calls_after_first                         # no second vision request
    assert db.query(AIPrediction).count() == 3 and db.query(ChickenImage).count() == 3 and db.query(DetectedChicken).count() == 3
    key = lambda r: [(c["detected_chicken_id"], c["effective_weight"]) for c in r["chickens"]]  # noqa: E731
    assert key(first) == key(second)


def test_each_chicken_history_image_is_cropped_from_its_own_box(env, monkeypatch):
    """Scan History shows ChickenImage.image_url: chicken N must show chicken N's region, never a neighbour's."""
    import io
    import os
    from PIL import Image
    from models.chicken_image import ChickenImage
    from models.detected_chicken import DetectedChicken
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    import services.ai_prediction_service as svc
    db, _ = env
    colours = {1: (255, 0, 0), 2: (0, 255, 0), 3: (0, 0, 255)}
    canvas = Image.new("RGB", (1600, 800), (128, 128, 128))   # <= MAX_SIDE: boxes and stored photo share one pixel space
    for i, rgb in colours.items():                     # _det(i): top-left (100*i, 100), 90x90 -> stored centre (100*i+45, 145)
        canvas.paste(Image.new("RGB", (90, 90), rgb), (100 * i, 100))
    buf = io.BytesIO()
    canvas.save(buf, "JPEG", quality=95)
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *_, **__: _result([_det(1, weight=1.5), _det(2, weight=2.0), _det(3, weight=2.5)]))
    DetectionService.detect_and_count(db, 1, buf.getvalue(), "FRONT", mode="multiple")
    AIPredictionService.predict(db, 1, "FRONT")
    for chicken in db.query(DetectedChicken).order_by(DetectedChicken.tracking_id).all():
        row = db.query(ChickenImage).filter(ChickenImage.detected_chicken_id == chicken.id).one()
        crop = Image.open(os.path.join(svc.UPLOAD_DIR, os.path.basename(row.image_url))).convert("RGB")
        centre = crop.getpixel((crop.width // 2, crop.height // 2))
        want = colours[chicken.tracking_id]
        assert max(abs(a - b) for a, b in zip(centre, want)) < 40, (chicken.tracking_id, centre, want)


# ---- health recovery in the real flow (mocked provider): one bounded second look for an unsettled chicken ----------------------
REGIONS = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
_GOOD_OBS = {"chicken_visible": True, "image_quality": {"usable": True}, "regions": {r: "VISIBLE" for r in REGIONS}, "observations": []}
_TIGHT_OBS = {"chicken_visible": True, "image_quality": {"usable": True},
              "regions": {r: ("VISIBLE" if r == "feathers" else "NOT_VISIBLE") for r in REGIONS}, "observations": []}


def _scripted_observer(monkeypatch, answers):
    calls = []

    def observe(crops, notes=None):
        calls.append(len(crops))
        out = answers.pop(0) if answers else [_TIGHT_OBS] * len(crops)
        assert len(out) == len(crops)
        return out, {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}

    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    return calls


def _scan(db, monkeypatch, n):
    from services.detection_service import DetectionService
    from services.ai_prediction_service import AIPredictionService
    monkeypatch.setattr("services.detection_service.analyze", lambda *_, **__: _result([_det(i) for i in range(1, n + 1)]))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", mode="multiple")
    return AIPredictionService.predict(db, 1, "FRONT")


def test_an_unsettled_chicken_is_recovered_once_and_only_that_chicken_is_resent(env, monkeypatch):
    db, _ = env
    calls = _scripted_observer(monkeypatch, [[_GOOD_OBS, _TIGHT_OBS], [_GOOD_OBS]])
    result = _scan(db, monkeypatch, 2)
    assert calls == [2, 1, 2]       # scan, ONE one-crop health recovery, then ONE batched weight fallback (no weights were returned)
    first, second = result["chickens"]
    assert first["screening_status"] == second["screening_status"] == "NO_VISIBLE_ABNORMALITIES"
    assert "health_recovery" not in first["health_screening"] and second["health_screening"]["health_recovery"]["resolved"] is True
    assert result["token_usage"]["health_recovery"]["resolved"] == 1


def test_a_chicken_that_stays_unclear_is_retried_exactly_once_and_never_forced_healthy(env, monkeypatch):
    db, _ = env
    calls = _scripted_observer(monkeypatch, [[_TIGHT_OBS], [_TIGHT_OBS]])
    c = _scan(db, monkeypatch, 1)["chickens"][0]
    assert calls == [1, 1, 1] and c["screening_status"] == "INSUFFICIENT_VISUAL_EVIDENCE"
    assert c["health_screening"]["health_status"] == "INSUFFICIENT_EVIDENCE" and c["health_screening"]["health_recovery"]["resolved"] is False
    assert c["market_status"] == "PENDING_ASSESSMENT" and c["market_ready"] is False


def test_recovery_can_be_switched_off(env, monkeypatch):
    db, _ = env
    monkeypatch.setenv("SCAN_HEALTH_RECOVERY", "false")
    calls = _scripted_observer(monkeypatch, [[_TIGHT_OBS]])
    assert _scan(db, monkeypatch, 1)["chickens"][0]["screening_status"] == "INSUFFICIENT_VISUAL_EVIDENCE" and calls == [1, 1]


# ---- a sign that review sets aside leaves the chicken unresolved -> the same single wider-framed second look, no more ---------
_RUFFLED_OBS = {**_GOOD_OBS, "observations": [{"region": "feathers", "symptom": "FEATHERS_RUFFLED", "status": "OBSERVED", "evidence": "x"}]}


def _with_reviewer(monkeypatch, verdict):
    from ai.agents import review_screenings
    from ai_fakes import Fake, make_orch, verdicts
    groq = Fake("groq", ["g"], verdicts(lambda c, s: verdict))
    monkeypatch.setattr("services.ai_prediction_service.review_screenings",
                        lambda items, scan_id=None: review_screenings(items, scan_id=scan_id, orchestrator=make_orch([groq])))
    return groq


def test_a_disputed_sign_gets_one_second_look_and_a_clean_second_look_makes_the_chicken_healthy(env, monkeypatch):
    db, _ = env
    groq = _with_reviewer(monkeypatch, "POSSIBLY_NORMAL")
    calls = _scripted_observer(monkeypatch, [[_RUFFLED_OBS], [_GOOD_OBS]])
    result = _scan(db, monkeypatch, 1)
    c = result["chickens"][0]
    assert calls[:2] == [1, 1] and len(groq.calls) == 1               # scan, then ONE one-crop second look (and one review)
    assert c["screening_status"] == "NO_VISIBLE_ABNORMALITIES" and c["health_screening"]["health_status"] == "HEALTHY"
    assert c["health_screening"]["review"]["second_look_after_review"] is True
    assert c["health_screening"]["provenance"]["recovery"] is True and c["health_screening"]["provenance"]["review"]
    assert result["token_usage"]["health_recovery_after_review"]["resolved"] == 1


def test_a_second_look_that_still_shows_the_sign_keeps_the_chicken_not_healthy(env, monkeypatch):
    db, _ = env
    _with_reviewer(monkeypatch, "POSSIBLY_NORMAL")
    _scripted_observer(monkeypatch, [[_RUFFLED_OBS], [_RUFFLED_OBS]])
    c = _scan(db, monkeypatch, 1)["chickens"][0]
    assert c["health_screening"]["health_status"] == "NOT_HEALTHY" and c["health_screening"]["visible_abnormalities"]


def test_a_second_look_that_cannot_settle_it_leaves_retake_photo_never_healthy(env, monkeypatch):
    db, _ = env
    _with_reviewer(monkeypatch, "POSSIBLY_NORMAL")
    calls = _scripted_observer(monkeypatch, [[_RUFFLED_OBS], [_TIGHT_OBS]])
    c = _scan(db, monkeypatch, 1)["chickens"][0]
    assert c["health_screening"]["health_status"] == "INSUFFICIENT_EVIDENCE" and calls[:2] == [1, 1]
    assert c["market_ready"] is False


def test_a_confirmed_concern_makes_no_extra_request(env, monkeypatch):
    db, _ = env
    _with_reviewer(monkeypatch, "SUPPORTED")
    _scripted_observer(monkeypatch, [[_RUFFLED_OBS]])
    result = _scan(db, monkeypatch, 1)
    assert result["chickens"][0]["health_screening"]["health_status"] == "NOT_HEALTHY"
    assert "health_recovery_after_review" not in result["token_usage"]          # no second look was spent


def test_the_second_look_after_review_can_be_switched_off_with_the_recovery_flag(env, monkeypatch):
    db, _ = env
    monkeypatch.setenv("SCAN_HEALTH_RECOVERY", "false")
    _with_reviewer(monkeypatch, "POSSIBLY_NORMAL")
    calls = _scripted_observer(monkeypatch, [[_RUFFLED_OBS]])
    c = _scan(db, monkeypatch, 1)["chickens"][0]
    assert c["health_screening"]["health_status"] == "INSUFFICIENT_EVIDENCE" and calls[0] == 1
