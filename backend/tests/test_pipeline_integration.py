"""Integration: optional evidence reaches the scan pipeline, the AI prompt and the weight designation."""
import json
from types import SimpleNamespace

import cv2
import numpy as np

from scan_cv import depth, enrich
from services.ai_prediction_service import AIPredictionService
from services.measurement_status import weight_status
from services import weight_evidence as we

CAL = {"available": True, "px_per_cm": 10.0, "method": "aruco_marker_plane"}


def seg(**kw):
    base = {"reliable": True, "oriented_length_px": 300.0, "oriented_width_px": 200.0, "mask_area_px": 40000,
            "mask_area_fraction": 0.2, "length_to_width": 1.5, "touches_edge": [],
            "contour_norm": [[0.2, 0.2], [0.8, 0.2], [0.8, 0.8], [0.2, 0.8]]}
    base.update(kw)
    return base


def det(s=None):
    return {"segmentation": s or seg(), "features": {}}


def chicken(mask=None, **kw):
    return SimpleNamespace(mask_features=json.dumps(mask) if mask is not None else None, scale_px_per_cm=None,
                           measured_weight_kg=None, measured_oil_ml=None, calibrated_weight_kg=None,
                           weight_eligibility="ELIGIBLE", **kw)


def test_enrichment_adds_geometry_but_no_depth_when_disabled(monkeypatch):
    monkeypatch.delenv("DEPTH_ESTIMATION_ENABLED", raising=False)
    d = det()
    out = enrich.enrich_detections(np.zeros((100, 100, 3), np.uint8), [d], CAL)
    assert out["geometry"] and d["features"]["geometry"]["length_cm"] == 30.0 and "depth" not in d["features"]


def test_unreliable_mask_gets_no_optional_evidence():
    d = det({"reliable": False, "reason": "LOW_MASK_QUALITY"})
    out = enrich.enrich_detections(np.zeros((50, 50, 3), np.uint8), [d], CAL)
    assert out["geometry"] is False and "geometry" not in d["features"]


def test_depth_failure_never_breaks_enrichment(monkeypatch):
    monkeypatch.setenv("DEPTH_ESTIMATION_ENABLED", "true")
    monkeypatch.setattr(depth, "depth_map", lambda img: (_ for _ in ()).throw(RuntimeError("boom")))
    d = det()
    out = enrich.enrich_detections(np.zeros((100, 100, 3), np.uint8), [d], CAL)
    assert out["depth"].startswith("DEPTH_FAILED") and d["features"]["geometry"]["available"] and "depth" not in d["features"]


def test_depth_features_use_the_shared_map_and_mask(monkeypatch):
    monkeypatch.setenv("DEPTH_ESTIMATION_ENABLED", "true")
    dm = np.full((100, 100), 0.2, np.float32)
    dm[20:80, 20:80] = 0.8
    monkeypatch.setattr(depth, "depth_map", lambda img: dm)
    d = det()
    enrich.enrich_detections(np.zeros((100, 100, 3), np.uint8), [d], CAL)
    assert d["features"]["depth"]["available"] and d["features"]["depth"]["metric"] is False


def test_contour_mask_covers_the_polygon():
    m = enrich.contour_mask(seg(), 100, 100)
    assert m is not None and 0.3 < m.mean() < 0.4


def test_prompt_notes_include_depth_as_relative_only():
    s = seg(depth={"available": True, "foreground_background_separation": 0.4, "relative_depth_spread": 0.2})
    note = AIPredictionService._describe(s, SimpleNamespace(scale_px_per_cm=10.0))
    assert "not centimetres" in note and "30 cm by 20 cm" in note
    assert "relative depth" not in (AIPredictionService._describe(seg()) or "")


def test_ai_estimate_is_designated_by_its_support():
    p = SimpleNamespace(estimated_weight=1.5, estimated_oil_ml=None)
    featured = AIPredictionService._effective_values(chicken(seg()), p)
    assert featured["weight_method"] == "legacy_visual" and featured["weight_basis"] == "feature_assisted"
    assert featured["weight_experimental"] and not featured["weight_verified"]
    assert AIPredictionService._effective_values(chicken(None), p)["weight_basis"] == "image_only"
    measured = AIPredictionService._effective_values(chicken(seg(), ), SimpleNamespace(estimated_weight=1.5, estimated_oil_ml=None))
    assert measured["weight_basis"] == "feature_assisted"
    scale = chicken(seg())
    scale.measured_weight_kg = 1.695
    assert AIPredictionService._effective_values(scale, p)["weight_basis"] is None


def test_unreliable_outline_alone_does_not_withhold_the_estimate():
    bad = chicken({"reliable": False, "reason": "IMPLAUSIBLE_MASK"})
    out = we.assess(bad)
    assert out["sufficient"] and out["basis"] == "image_only"
    assert AIPredictionService._effective_values(bad, SimpleNamespace(estimated_weight=1.5, estimated_oil_ml=None))[
        "weight_basis"] == "image_only"


def test_missing_marker_depth_or_landmarks_never_withhold(monkeypatch):
    monkeypatch.delenv("DEPTH_ESTIMATION_ENABLED", raising=False)
    c = chicken(seg())                                    # reliable outline, no scale, no depth, no landmarks
    assert we.assess(c, {"image_quality": {"usable": True, "issues": []}})["sufficient"]


def test_disagreement_or_unavailable_second_model_never_withholds():
    c = chicken(seg())
    for dv in ({"status": "CONTRADICTION", "contradictions": ["chicken_visible", "whole_body_visible", "posture"]},
               {"status": "SECONDARY_UNAVAILABLE"}):
        assert we.assess(c, {"dual_vision": dv})["sufficient"]


def test_significant_recoverable_problems_withhold_with_a_specific_reason():
    c = chicken(seg())
    cases = [({"usable": False, "issues": ["motion blur"]}, "BLURRY"), ({"usable": False, "issues": ["too dark"]}, "POOR_LIGHTING"),
             ({"usable": False, "issues": []}, "IMAGE_UNUSABLE")]
    for quality, code in cases:
        out = we.assess(c, {"image_quality": quality})
        assert not out["sufficient"] and out["reason"] == code
    for status, code in (("TOO_CLOSE", "TOO_CLOSE"), ("TOO_FAR", "TOO_FAR"), ("PARTIALLY_VISIBLE", "PARTLY_VISIBLE"),
                         ("OBSTRUCTED", "OBSTRUCTED")):
        assert we.assess(chicken(seg(), validation_status=status))["reason"] == code


def test_corrective_instructions_are_specific_per_failure():
    messages = set()
    for code in ("BLURRY", "POOR_LIGHTING", "IMAGE_UNUSABLE", "TOO_CLOSE", "TOO_FAR", "PARTLY_VISIBLE", "OBSTRUCTED"):
        status = weight_status(chicken(seg()), None, note=code)
        assert not status["available"] and status["reasons"][0]["code"] == code
        messages.add(status["reasons"][0]["action"])
    assert len(messages) == 7                                # no two failures share the same instruction
    ineligible = chicken(seg(), validation_status="TOO_FAR")
    ineligible.weight_eligibility = "INELIGIBLE"
    assert weight_status(ineligible, None)["reasons"][0]["code"] == "TOO_FAR"


def test_unreadable_scale_is_a_hint_and_never_blocks_the_estimate():
    assert we.hints({"scale_reading": {"status": "NOT_LEGIBLE"}}) == ["SCALE_UNREADABLE"]
    assert we.hints({"scale_reading": {"status": "SUGGESTED"}}) == []
    s = weight_status(chicken(seg()), 1.5, hints=["SCALE_UNREADABLE"])
    assert s["available"] and s["hints"][0]["code"] == "SCALE_UNREADABLE" and "display" in s["hints"][0]["action"]
    assert "hints" not in weight_status(chicken(seg()), 1.5)


def test_history_rows_restore_the_specific_note():
    pred = SimpleNamespace(estimated_weight=None, estimated_oil_ml=None,
                           health_screening=json.dumps({"visual_weight_note": "BLURRY"}))
    out = AIPredictionService._effective_values(chicken(seg()), pred)
    assert out["effective_weight"] is None and out["weight_status"]["reasons"][0]["code"] == "BLURRY"


def test_health_screening_survives_when_weight_is_withheld():
    # the note/hint logic only touches weight status; it has no access to, and never edits, the screening result
    screening = {"status": "NO_VISIBLE_ABNORMALITIES", "image_quality": {"usable": False, "issues": ["blur"]}}
    assert not we.assess(chicken(seg()), screening)["sufficient"] and screening["status"] == "NO_VISIBLE_ABNORMALITIES"


def test_dual_vision_step_is_inert_and_safe_when_disabled(monkeypatch):
    monkeypatch.delenv("DUAL_VISION_ENABLED", raising=False)
    screenings = [{"visual_weight_kg": 1.5}]
    out = we.run_dual_vision(screenings, [None], [b"img"])
    assert out["requests"] == 0 and "dual_vision" not in screenings[0]


def _dv_orch():
    from ai.config import DEFAULT_ROUTES, Settings
    from ai.orchestrator import Orchestrator
    from ai_fakes import Fake
    answer = {"chicken_visible": True, "whole_body_visible": True, "posture": "sitting", "scale_visible": True,
              "scale_display": "digital", "scale_value": 2.2, "scale_unit": "kg"}
    sec = Fake("openrouter_vision", [], lambda *a: json.dumps(answer), vision=["m:free"])
    routes = {k: list(v) for k, v in DEFAULT_ROUTES.items()}
    routes["visual_verification"] = ["openrouter_vision"]
    return sec, Orchestrator(Settings(providers={"openrouter_vision": sec.config}, routes=routes, max_tokens={}),
                             {"openrouter_vision": sec})


def test_dual_vision_runs_conditionally_records_conflict_and_keeps_scale_reading(monkeypatch):
    from schemas.analysis_schema import ChickenObservation
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    sec, orch = _dv_orch()
    obs = ChickenObservation.model_validate({"chicken_visible": True, "scene": {"posture": "standing", "scale_visible": True},
                                             "scale_reading": {"visible": True, "legible": True, "value": 1.695,
                                                               "unit": "kg", "display_type": "digital"}})
    with_scale = {"scale_reading": {"status": "SUGGESTED", "suggested_weight_kg": 1.695}}
    nothing = {"scale_reading": {"status": "NOT_PRESENT"}}              # no weight guess, no scale: not worth a request
    out = we.run_dual_vision([with_scale, nothing], [obs, obs], [b"a", b"b"], orchestrator=orch)
    assert out["requests"] == 1 and len(sec.calls) == 1
    dv = with_scale["dual_vision"]
    assert dv["status"] == "CONTRADICTION" and "scale_value" in dv["contradictions"] and dv["dual_verified"] is False
    assert with_scale["scale_reading"]["suggested_weight_kg"] == 1.695     # never overridden by the second model
    assert with_scale["scale_reading"]["dual_vision_conflict"] is True and "dual_vision" not in nothing


def test_dual_vision_request_cap_per_scan(monkeypatch):
    from schemas.analysis_schema import ChickenObservation
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    sec, orch = _dv_orch()
    obs = ChickenObservation.model_validate({})
    screenings = [{"visual_weight_kg": 1.5} for _ in range(5)]
    out = we.run_dual_vision(screenings, [obs] * 5, [b"x"] * 5, orchestrator=orch)
    assert out["requests"] <= we.MAX_DUAL_PER_SCAN and len(sec.calls) <= we.MAX_DUAL_PER_SCAN


def test_depth_model_is_released_after_each_photo_by_default(monkeypatch):
    monkeypatch.setenv("DEPTH_ESTIMATION_ENABLED", "true")
    monkeypatch.delenv("DEPTH_KEEP_LOADED", raising=False)
    released = []
    monkeypatch.setattr(depth, "depth_map", lambda img: np.zeros((100, 100), np.float32) + 0.5)
    monkeypatch.setattr(depth, "release", lambda: released.append(1))
    enrich.enrich_detections(np.zeros((100, 100, 3), np.uint8), [det()], CAL)
    assert released == [1]
    monkeypatch.setenv("DEPTH_KEEP_LOADED", "true")
    enrich.enrich_detections(np.zeros((100, 100, 3), np.uint8), [det()], CAL)
    assert released == [1]
