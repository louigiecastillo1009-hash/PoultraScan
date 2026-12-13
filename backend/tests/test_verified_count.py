import json

import cv2
import numpy as np
import pytest

from ai import chicken_count as cc
from ai.config import DEFAULT_ROUTES, Settings
from ai.orchestrator import Orchestrator
from ai_fakes import Fake
from scan_cv import counting, pipeline
from scan_cv.config import ScanParams
from services import scan_validation_service as svc

P = ScanParams()


def box(x1, y1, x2, y2, c):
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": c}


IMG = np.random.default_rng(0).integers(90, 190, (800, 1000, 3), dtype=np.uint8)
DATA = cv2.imencode(".jpg", IMG, [cv2.IMWRITE_JPEG_QUALITY, 95])[1].tobytes()
CHICKEN = box(300, 200, 700, 600, 0.9)


def scores(monkeypatch, *values):
    it = iter(values)
    monkeypatch.setattr(counting, "_crop_score", lambda image, b: next(it))


def test_a_single_box_is_untouched_and_costs_no_classifier_call(monkeypatch):
    monkeypatch.setattr(counting, "_crop_score", lambda *a: pytest.fail("classifier must not run for one box"))
    out, info = counting.resolve(IMG, [CHICKEN], P, single=True)
    assert out == [CHICKEN] and info["state"] == "CLEAR" and info["raw_boxes"] == 1


def test_weak_box_the_classifier_rejects_is_a_background_false_positive(monkeypatch):
    scores(monkeypatch, 0.0)                                                   # e.g. the drum under the scale
    out, info = counting.resolve(IMG, [CHICKEN, box(50, 400, 950, 790, 0.56)], P, single=True)
    assert out == [CHICKEN] and info["dropped"][0]["reason"] == "background_false_positive"


def test_weak_box_that_looks_like_a_chicken_is_still_counted_as_a_second_chicken(monkeypatch):
    scores(monkeypatch, 0.9)
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 960, 600, 0.60)], P, single=True)
    assert len(out) == 2 and not info["dropped"] and info["state"] == "CLEAR"


def test_two_clearly_separate_chickens_stay_two(monkeypatch):
    scores(monkeypatch, 0.95)
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.88)], P, single=True)
    assert len(out) == 2 and info["ambiguous"] == []


def test_unknown_classifier_is_not_treated_as_a_rejection(monkeypatch):
    scores(monkeypatch, None)                                                  # model missing: no evidence either way
    out, info = counting.resolve(IMG, [CHICKEN, box(50, 400, 950, 790, 0.56)], P, single=True)
    assert len(out) == 2 and not info["dropped"]


def test_confident_but_classifier_negative_box_is_ambiguous_live_keeps_it(monkeypatch):
    scores(monkeypatch, 0.0)
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.85)], P, single=True)      # no checker = live frame
    assert len(out) == 2 and info["ambiguous"][0]["why"] == "classifier_negative" and info["state"] == "CLEAR"


def test_final_photo_ambiguity_without_a_verifier_answer_is_uncertain_not_assumed(monkeypatch):
    scores(monkeypatch, 0.0, 0.0)
    for answer in (None, {"count": None}):
        out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.85)], P, single=True,
                                     checker=lambda b, a=answer: a, image_bytes=DATA)
        assert info["state"] == "UNCERTAIN" and len(out) == 2                    # nothing hidden, nothing guessed


def test_verifier_says_one_chicken_extra_box_is_discarded(monkeypatch):
    scores(monkeypatch, 0.0)
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.85)], P, single=True,
                                 checker=lambda b: {"count": 1}, image_bytes=DATA)
    assert out == [CHICKEN] and info["verified_by"] == "vision" and info["dropped"][0]["reason"] == "vision_confirmed_not_distinct"


def test_verifier_says_two_chickens_keeps_both(monkeypatch):
    scores(monkeypatch, 0.0)
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.85)], P, single=True,
                                 checker=lambda b: {"count": 2}, image_bytes=DATA)
    assert len(out) == 2 and info["state"] == "CLEAR"


def test_verifier_cannot_override_two_confident_local_chickens_downwards(monkeypatch):
    scores(monkeypatch, 0.95, 0.0)
    boxes = [CHICKEN, box(720, 200, 980, 600, 0.88), box(10, 10, 200, 200, 0.80)]
    out, info = counting.resolve(IMG, boxes, P, single=True, checker=lambda b: {"count": 1}, image_bytes=DATA)
    assert info["state"] == "UNCERTAIN"                                          # local evidence says >=2; do not obey blindly


def test_a_checker_that_raises_leaves_the_count_uncertain(monkeypatch):
    scores(monkeypatch, 0.0)

    def boom(_):
        raise RuntimeError("provider down")
    out, info = counting.resolve(IMG, [CHICKEN, box(720, 200, 980, 600, 0.85)], P, single=True, checker=boom, image_bytes=DATA)
    assert info["state"] == "UNCERTAIN"


def test_partial_overlap_is_ambiguous_and_never_silently_merged(monkeypatch):
    scores(monkeypatch, 0.8)                                                   # chicken-like crop that overlaps the first box
    out, info = counting.resolve(IMG, [CHICKEN, box(300, 330, 560, 640, 0.80)], P, single=True)
    assert info["ambiguous"][0]["why"] == "overlapping_boxes" and len(out) == 2


def test_multiple_scan_never_discards_weak_boxes_or_runs_the_classifier_on_confident_ones(monkeypatch):
    monkeypatch.setattr(counting, "_crop_score", lambda *a: 0.0)
    out, info = counting.resolve(IMG, [CHICKEN, box(10, 10, 200, 200, 0.58), box(720, 200, 980, 600, 0.9)], P, single=False)
    assert len(out) == 3 and not info["dropped"]


# ------------------------------------------------------- analyze(): end-to-end verdicts and messages ------------
def run(monkeypatch, boxes, classifier, checker=None, mode="single", final=True):
    monkeypatch.setattr(pipeline, "detect", lambda *_: boxes)
    monkeypatch.setattr(counting, "_crop_score", lambda image, b: classifier(b))
    verifier = (lambda b: {"present": True, "count": len(boxes)}) if final else None
    return pipeline.analyze(DATA, mode, verifier=verifier, count_checker=checker)


def test_one_chicken_plus_a_background_box_passes_a_single_scan(monkeypatch):
    out = run(monkeypatch, [CHICKEN, box(50, 400, 950, 790, 0.56)], lambda b: 0.0 if b["confidence"] < 0.6 else 0.9)
    assert out["total_detected"] == 1 and out["accepted"] and out["guidance"]["code"] == "READY"
    assert out["count_resolution"]["dropped"][0]["reason"] == "background_false_positive"


def test_two_real_chickens_still_fail_a_single_scan_with_the_correct_message(monkeypatch):
    out = run(monkeypatch, [CHICKEN, box(720, 200, 980, 600, 0.88)], lambda b: 0.95)
    assert out["total_detected"] == 2 and not out["accepted"] and out["guidance"]["code"] == "MULTIPLE_DETECTED"
    assert out["guidance"]["upload_message"] == "Multiple chickens detected. Use Multiple Chicken Scan."


def test_uncertain_count_gets_its_own_message_not_the_multiple_chicken_message(monkeypatch):
    out = run(monkeypatch, [CHICKEN, box(720, 200, 980, 600, 0.85)], lambda b: 0.0 if b["confidence"] < 0.9 else 0.9,
              checker=lambda b: None)
    g = out["guidance"]
    assert g["code"] == "COUNT_UNCERTAIN" and not out["accepted"] and "only one chicken" in g["upload_message"]
    assert "Multiple chickens" not in g["upload_message"]


def test_ambiguity_resolved_by_vision_passes_and_is_labelled_as_vision_verified(monkeypatch):
    out = run(monkeypatch, [CHICKEN, box(720, 200, 980, 600, 0.85)], lambda b: 0.0 if b["confidence"] < 0.9 else 0.9,
              checker=lambda b: {"count": 1})
    assert out["accepted"] and out["total_detected"] == 1 and out["count_resolution"]["verified_by"] == "vision"


def test_live_frames_never_call_the_checker(monkeypatch):
    def boom(_):
        pytest.fail("no AI request during live preview")
    out = run(monkeypatch, [CHICKEN, box(720, 200, 980, 600, 0.85)], lambda b: 0.0, checker=boom, final=False)
    assert out["total_detected"] == 2 and out["guidance"]["code"] == "MULTIPLE_DETECTED"


def test_no_chicken_and_scale_only_photos_are_still_rejected(monkeypatch):
    out = run(monkeypatch, [], lambda b: 0.0, final=False)
    assert out["guidance"]["code"] == "NO_CHICKEN" and out["guidance"]["upload_message"] == "No chicken detected. Try a clearer photo."


# ------------------------------------------------------------- the vision count helper ------------------------------
def test_combine_requires_agreement_and_never_guesses():
    assert cc.combine(1, 1) == {"count": 1, "sources": ["primary", "secondary"], "agree": True}
    assert cc.combine(1, 2)["count"] is None and cc.combine(1, 2)["agree"] is False
    assert cc.combine(None, 3)["count"] == 3 and cc.combine(2, None)["count"] == 2
    assert cc.combine(None, None)["count"] is None


@pytest.mark.parametrize("bad", ["x", [], {}, {"chicken_count": -1}, {"chicken_count": 1.5}, {"chicken_count": True}, {"chicken_count": 999}])
def test_count_answers_are_validated(bad):
    with pytest.raises(ValueError):
        cc.validate(bad)
    assert cc.validate({"chicken_count": 2}) == 2


def orch_with(secondary):
    routes = {k: list(v) for k, v in DEFAULT_ROUTES.items()}
    routes["dual_vision"] = ["openrouter_vision"]
    return Orchestrator(Settings(providers={secondary.name: secondary.config}, routes=routes, max_tokens={}), {secondary.name: secondary})


def test_secondary_count_uses_only_the_dedicated_key_and_never_shows_local_boxes(monkeypatch):
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    secondary = Fake("openrouter_vision", [], lambda *a: json.dumps({"chicken_count": 1}), vision=["m:free"])
    assert cc.ask_secondary(b"img", orch_with(secondary)) == 1
    assert "box" not in secondary.calls[0]["user"].lower().replace("boxes", "")      # not anchored by detector output


def test_secondary_count_is_none_when_disabled_or_invalid(monkeypatch):
    secondary = Fake("openrouter_vision", [], lambda *a: json.dumps({"chicken_count": "many"}), vision=["m:free"])
    monkeypatch.delenv("DUAL_VISION_ENABLED", raising=False)
    assert cc.ask_secondary(b"img", orch_with(secondary)) is None and secondary.calls == []
    monkeypatch.setenv("DUAL_VISION_ENABLED", "true")
    assert cc.ask_secondary(b"img", orch_with(secondary)) is None


def test_service_count_check_combines_primary_chain_and_dedicated_verifier(monkeypatch):
    monkeypatch.setattr(svc, "_vision_check", lambda b: {"present": True, "count": 1})
    monkeypatch.setattr(cc, "ask_secondary", lambda b, orch=None: 1)
    assert svc._count_check(b"x")["count"] == 1
    monkeypatch.setattr(cc, "ask_secondary", lambda b, orch=None: 2)
    assert svc._count_check(b"x")["count"] is None                              # disagreement: uncertain
    monkeypatch.setattr(svc, "_vision_check", lambda b: None)                   # primary unavailable (e.g. Gemini down)
    assert svc._count_check(b"x")["count"] == 2
    monkeypatch.setattr(svc, "_vision_check", lambda b: {"present": False, "count": 0})
    monkeypatch.setattr(cc, "ask_secondary", lambda b, orch=None: None)
    assert svc._count_check(b"x")["count"] == 0
    monkeypatch.setattr(svc, "_vision_check", lambda b: (_ for _ in ()).throw(RuntimeError("down")))
    assert svc._count_check(b"x")["count"] is None


# --------------------------------------- real photograph regression (skipped when the private dataset is absent) -------------
import os  # noqa: E402

REAL = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset")


def _real_photo(substr):
    from services import research_dataset as rd
    if not os.path.isdir(REAL):
        return None
    entries = rd.unique(rd.discover(REAL))
    return next((os.path.join(REAL, e["filename"]) for e in entries if e["sample_id"] == substr), None)


@pytest.mark.skipif(_real_photo("cw-3c47cee950") is None, reason="private chicken photos not present")
def test_real_photo_one_chicken_on_a_scale_beside_a_drum_is_one_chicken():
    """Reproduced defect: a chicken on a weighing scale plus a 0.56-confidence box on the blue drum read as '2 chickens'."""
    from services.scan_validation_service import prepare_image
    data = prepare_image(open(_real_photo("cw-3c47cee950"), "rb").read())
    out = pipeline.analyze(data, "single", verifier=lambda b: {"present": True, "count": 1})
    assert out["total_detected"] == 1 and out["guidance"]["code"] != "MULTIPLE_DETECTED"
    assert [d["reason"] for d in out["count_resolution"]["dropped"]] == ["background_false_positive"]
