"""Enhanced Scan: two photos of ONE chicken, combined features, merged observations."""
import json

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from services.feature_aggregation import aggregate, colour_distance, consistency, merge_observation
from test_scan_validation_integration import _det, _result, photo

REGIONS = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
META = {"requests": 1, "prompt_tokens": 0, "output_tokens": 0, "providers": ["mock"], "failed": False}


def seg(length=300.0, width=150.0, frac=0.12, signature=None, reliable=True):
    if not reliable:
        return {"reliable": False, "reason": "LOW_MASK_QUALITY", "sam_score": 0.4}
    return {"reliable": True, "sam_score": 0.95, "mask_fill_of_box": 0.6, "mask_area_px": 20000,
            "mask_area_fraction": frac, "oriented_length_px": length, "oriented_width_px": width,
            "length_to_width": round(length / width, 3), "solidity": 0.9, "touches_edge": [],
            "oriented_angle_deg": 3.0, "centroid_norm": [0.5, 0.5], "contour_norm": [[0.1, 0.1]] * 8,
            "colour_signature": signature if signature is not None else [0.5, 0.5] + [0.0] * 46}


# ---- pure aggregation --------------------------------------------------------------------------
def test_ratios_are_combined_but_pixel_sizes_of_different_photos_are_not():
    out = aggregate(seg(300, 150), seg(280, 120, 0.09))
    c = out["combined"]
    assert c["side_height_to_length"] == 0.5 and c["top_width_to_length"] == pytest.approx(0.429, abs=0.001)
    assert c["height_to_width"] == pytest.approx(1.167, abs=0.003)
    assert not any(k.endswith("_px") for k in c) and "physical_scale" in out["missing"]
    assert not any(k.endswith("_cm") for k in c)                    # no centimetres without a marker


def test_centimetres_use_each_photos_own_scale_never_the_other_photos():
    out = aggregate(seg(300, 150), seg(280, 120), side_scale_px_per_cm=10.0, top_scale_px_per_cm=8.0)
    c = out["combined"]
    assert c["body_length_cm"] == 30.0 and c["body_height_cm"] == 15.0 and c["body_width_cm"] == 15.0
    only_side = aggregate(seg(), seg(), side_scale_px_per_cm=10.0)["combined"]
    assert "body_length_cm" in only_side and "body_width_cm" not in only_side


def test_a_view_without_a_reliable_outline_does_not_discard_the_other():
    out = aggregate(seg(), seg(reliable=False))
    assert "top_outline" in out["missing"] and out["combined"]["side_height_to_length"] == 0.5
    assert "top_width_to_length" not in out["combined"]
    assert aggregate(None, None)["combined"] == {}


def test_consistency_flags_different_looking_birds_and_always_needs_the_users_word():
    white = [0.0, 0.0, 0.0, 1.0] + [0.0] * 44
    black = [1.0] + [0.0] * 47
    assert colour_distance(white, white) == 0.0 and colour_distance(white, black) == 1.0
    same = consistency(seg(), seg(), None)
    assert same["same_chicken"] is True and same["needs_confirmation"] is True
    diff = consistency(seg(signature=white), seg(signature=black), True)
    assert diff["same_chicken"] is False                    # the user said yes, the photos disagree: not trusted
    assert consistency(seg(), seg(), False)["same_chicken"] is False
    assert consistency(seg(), seg(reliable=False), None)["same_chicken"] is None


def test_merged_observation_reports_a_sign_seen_in_both_photos_once_and_keeps_the_best_visibility():
    base = {"regions": {r: "NOT_VISIBLE" for r in REGIONS}, "chicken_visible": True, "image_quality": {"usable": False},
            "observations": [{"region": "eyes", "symptom": "EYE_DISCHARGE", "status": "UNCERTAIN", "evidence": "side"}],
            "visual_weight_kg": 1.8, "scene": {"posture": "sitting"}}
    top = {"regions": {**{r: "NOT_VISIBLE" for r in REGIONS}, "feathers": "VISIBLE", "eyes": "PARTLY_VISIBLE"},
           "chicken_visible": True, "image_quality": {"usable": True},
           "observations": [{"region": "eyes", "symptom": "EYE_DISCHARGE", "status": "OBSERVED", "evidence": "top"},
                            {"region": "feathers", "symptom": "RUFFLED", "status": "UNCERTAIN", "evidence": "top"}],
           "visual_weight_kg": 9.9}
    merged = merge_observation(base, top)
    assert merged["regions"]["feathers"] == "VISIBLE" and merged["regions"]["eyes"] == "PARTLY_VISIBLE"
    keys = [(o["region"], o["symptom"]) for o in merged["observations"]]
    assert sorted(keys) == [("eyes", "EYE_DISCHARGE"), ("feathers", "RUFFLED")]       # no duplicate finding
    assert next(o for o in merged["observations"] if o["region"] == "eyes")["status"] == "OBSERVED"
    assert merged["visual_weight_kg"] == 1.8 and merged["scene"] == {"posture": "sitting"}   # primary photo
    assert merged["image_quality"]["usable"] is True                                          # either usable photo is enough


# ---- the workflow through the services ------------------------------------------------------------
@pytest.fixture
def env(tmp_path, monkeypatch):
    from database.base import Base
    from models.user import User  # noqa: F401
    from models.scan_session import ScanSession, ScanType

    monkeypatch.setattr("utils.image_storage.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("services.ai_prediction_service.UPLOAD_DIR", str(tmp_path))
    seen = {}

    def observe(crops, notes=None):
        seen.update(crops=len(crops), notes=notes)
        base = {"chicken_visible": True, "image_quality": {"usable": True},
                "regions": {r: "VISIBLE" for r in REGIONS}, "observations": []}
        return [{**base, "visual_weight_kg": 1.8 if i == 0 else 9.9} for i in range(len(crops))], dict(META)

    monkeypatch.setattr("services.ai_prediction_service.observe_chickens", observe)
    monkeypatch.setattr("services.ai_prediction_service.get_disease_insights_batch", lambda items: [
        {"estimated_weight": 0, "estimated_oil_ml": 0, "weight_confidence": 0, "market_ready": False, "tips": "t"}
        for _ in items])
    monkeypatch.setattr("utils.scale_reader.read_scale", lambda b: None)
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(ScanSession(id=1, farm_id=1, scan_type=ScanType.UPLOAD))
        db.commit()
        yield db, seen


def _with_seg(segmentation, **kw):
    d = _det(1, **kw)
    d["segmentation"] = segmentation
    d["box_norm"] = {"x": 0.1, "y": 0.1, "width": 0.1, "height": 0.2}
    return d


def test_top_photo_before_the_side_photo_is_refused(env, monkeypatch):
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: _result([_with_seg(seg())], mode="single"))
    with pytest.raises(HTTPException) as error:
        DetectionService.detect_and_count(db, 1, photo(), "TOP", "single")
    assert error.value.status_code == 409


def test_side_plus_top_gives_one_chicken_with_both_views_and_one_vision_request(env, monkeypatch):
    from models.detected_chicken import DetectedChicken
    from schemas.ai_prediction_schema import BatchPredictionResponseSchema
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, seen = env
    results = iter([_result([_with_seg(seg(300, 150))], mode="single"),
                    _result([_with_seg(seg(280, 120, 0.09))], mode="single")])
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: next(results))

    side = DetectionService.detect_and_count(db, 1, photo(), "SIDE", "single")
    top = DetectionService.detect_and_count(db, 1, photo(), "TOP", "single", same_chicken=True)
    assert side["total_chickens"] == 1 and top["total_chickens"] == 1
    assert db.query(DetectedChicken).count() == 1               # the top photo never becomes a second chicken
    stored = json.loads(db.query(DetectedChicken).one().mask_features)
    assert stored["reliable"] is True and stored["top_view"]["user_confirmed"] is True
    assert "contour_norm" in stored                              # kept in the database, never sent to the app
    assert "mask" in top["detections"][0] and "contour_norm" not in json.dumps(top["detections"][0]["mask"])

    result = AIPredictionService.predict(db, 1, "SIDE")
    BatchPredictionResponseSchema.model_validate(result)
    assert len(result["chickens"]) == 1
    assert seen["crops"] == 2 and len(seen["notes"]) == 2         # two images, one request
    assert "side view" in seen["notes"][0] and "top view" in seen["notes"][1]
    assert "cm" not in seen["notes"][0].replace("no marker scale", "")   # no centimetres invented
    info = result["chickens"][0]["health_screening"]["scan_info"]
    assert info["scan_method"] == "enhanced" and info["views"] == ["side", "top"]
    assert info["weight_context"] == "features"
    assert info["aggregate"]["combined"]["height_to_width"] > 0
    assert info["consistency"]["same_chicken"] is True and info["consistency"]["user_confirmed"] is True
    assert result["chickens"][0]["ai_visual_weight_kg"] == 1.8    # the primary photo guess, never the top photo 9.9


def test_quick_scan_is_labelled_and_uses_features_when_the_outline_is_reliable(env, monkeypatch):
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, seen = env
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: _result([_with_seg(seg())], mode="single"))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", "single")
    result = AIPredictionService.predict(db, 1, "FRONT")
    info = result["chickens"][0]["health_screening"]["scan_info"]
    assert info["scan_method"] == "quick" and info["weight_context"] == "features" and "aggregate" not in info
    assert seen["crops"] == 1 and "silhouette covers" in seen["notes"][0]


def test_without_a_reliable_outline_the_ai_gets_no_invented_facts(env, monkeypatch):
    from services.ai_prediction_service import AIPredictionService
    from services.detection_service import DetectionService
    db, seen = env
    monkeypatch.setattr("services.detection_service.analyze",
                        lambda *a, **k: _result([_with_seg(seg(reliable=False))], mode="single"))
    DetectionService.detect_and_count(db, 1, photo(), "FRONT", "single")
    result = AIPredictionService.predict(db, 1, "FRONT")
    info = result["chickens"][0]["health_screening"]["scan_info"]
    assert info["weight_context"] == "none" and info["segmentation"] == "unreliable"
    assert seen.get("notes") is None


def test_retaking_the_top_photo_replaces_only_that_photo(env, monkeypatch):
    from models.scan_photo import ScanPhoto
    from services.detection_service import DetectionService
    db, _ = env
    monkeypatch.setattr("services.detection_service.analyze", lambda *a, **k: _result([_with_seg(seg())], mode="single"))
    DetectionService.detect_and_count(db, 1, photo(), "SIDE", "single")
    DetectionService.detect_and_count(db, 1, photo(), "TOP", "single")
    DetectionService.detect_and_count(db, 1, photo(), "TOP", "single", same_chicken=False)
    assert sorted(p.angle for p in db.query(ScanPhoto).all()) == ["SIDE", "TOP"]
