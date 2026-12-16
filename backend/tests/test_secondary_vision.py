"""Secondary-vision localization and recovery: software correctness with mocked providers and a stubbed detector/classifier.

These tests prove the plumbing (coordinates, validation, budgets, failure handling, duplicate and identity rules). They do NOT
show that any real vision model can localize real chickens: a mocked answer that says "six chickens" proves nothing about a model.
"""
import dataclasses
import json
import threading

import numpy as np
import pytest

from ai import resilience
from scan_cv import object_validation as OV
from scan_cv import pipeline, secondary_recovery as SR, secondary_vision as SV
from scan_cv.config import ScanParams
from scan_cv.validation import READY, validate_detections

P = ScanParams()
W, H = 1000, 800


def box(x1, y1, x2, y2, conf=0.9, **extra):
    return {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2), "confidence": conf, **extra}


@pytest.fixture(autouse=True)
def _fresh_breaker():
    resilience.breaker.reset()
    yield
    resilience.breaker.reset()


@pytest.fixture
def image():
    return np.random.default_rng(5).integers(0, 255, (H, W, 3), dtype=np.uint8)


def cfg(**kw):
    base = dict(enabled=True, provider="openrouter", api_key="k", model="vendor/model-a:free", mode="adaptive", daily_budget=50,
                bbox_format="xyxy_1000")
    base.update(kw)
    return SV.SecondaryConfig(**base)


def answer(cands, count=None, uncertain=False):
    return json.dumps({"visible_count": count, "missed_candidates": cands, "scene_uncertain": uncertain})


def cand(i, bbox, vis="mostly_visible"):
    return {"candidate_id": f"secondary_{i}", "bbox": bbox, "visibility": vis}


# ------------------------------------------------------------------------------------------------ coordinates
def test_documented_conversion_example_1920x1080():
    frac = SV.normalise_box([280, 350, 450, 590], "xyxy_1000")
    px = SV.to_pixels(frac, 1920, 1080)
    assert [round(px[k]) for k in ("x1", "y1", "x2", "y2")] == [538, 378, 864, 637]


def test_provider_orderings_give_the_same_pixels():
    a = SV.to_pixels(SV.normalise_box([280, 350, 450, 590], "xyxy_1000"), 1920, 1080)
    b = SV.to_pixels(SV.normalise_box([350, 280, 590, 450], "yxyx_1000"), 1920, 1080)     # y-first (Gemini convention)
    c = SV.to_pixels(SV.normalise_box([0.28, 0.35, 0.45, 0.59], "xyxy_unit"), 1920, 1080)
    d = SV.to_pixels(SV.normalise_box([0.35, 0.28, 0.59, 0.45], "yxyx_unit"), 1920, 1080)
    for other in (b, c, d):
        assert all(abs(a[k] - other[k]) < 1e-6 for k in a)


def test_portrait_and_landscape_use_their_own_dimensions():
    f = SV.normalise_box([100, 200, 300, 600], "xyxy_1000")
    land, port = SV.to_pixels(f, 2000, 1000), SV.to_pixels(f, 1000, 2000)
    assert (land["x2"], land["y2"]) == (600, 600) and (port["x2"], port["y2"]) == (300, 1200)


def test_resizing_does_not_change_normalised_meaning_and_pixel_format_maps_back_through_the_sent_size():
    f = SV.normalise_box([200, 100, 400, 300], "xyxy_px", sent_size=(1000, 500))          # box in the resized image's pixels
    px = SV.to_pixels(f, 4000, 2000)                                                       # original is 4x larger
    assert [px[k] for k in ("x1", "y1", "x2", "y2")] == [800, 400, 1600, 1200]
    assert SV.normalise_box([200, 100, 400, 300], "xyxy_px") is None                       # no sent size: cannot be mapped


@pytest.mark.parametrize("raw", [[450, 350, 280, 590], [280, 590, 450, 350], [10, 10, 10, 50], [-50, 0, 300, 300],
                                 [0, 0, 1200, 500], [1, 2, 3], "abc", None, [float("nan"), 0, 5, 5], ["a", "b", "c", "d"]])
def test_invalid_coordinates_are_rejected_not_repaired(raw):
    assert SV.normalise_box(raw, "xyxy_1000") is None


def test_a_tiny_overshoot_is_clamped_to_the_frame():
    assert SV.normalise_box([-5, 0, 1005, 500], "xyxy_1000") == (0.0, 0.0, 1.0, 0.5)


def test_reversed_ordering_is_not_silently_swapped_when_the_configured_format_disagrees():
    # y-first numbers read as x-first give max < min for this box: rejected, so a format mismatch cannot move a box
    assert SV.normalise_box([600, 100, 700, 500], "xyxy_1000") is not None            # plausible as x-first
    assert SV.normalise_box([600, 100, 500, 700], "xyxy_1000") is None


# ------------------------------------------------------------------------------------------------ parsing
def test_one_valid_candidate_is_parsed_into_pixels():
    p = SV.parse_response(answer([cand(1, [280, 350, 450, 590])], count=6), W, H, "xyxy_1000")
    assert p.visible_count == 6 and len(p.proposals) == 1                               # the count is advisory, nothing else
    assert [round(p.proposals[0].box[k]) for k in ("x1", "y1", "x2", "y2")] == [280, 280, 450, 472]


def test_multiple_candidates_in_one_response():
    p = SV.parse_response(answer([cand(1, [100, 100, 300, 400]), cand(2, [600, 500, 800, 800])]), W, H, "xyxy_1000")
    assert [x.candidate_id for x in p.proposals] == ["secondary_1", "secondary_2"]


@pytest.mark.parametrize("text", ["there are six chickens", "", None, "[1,2,3]", '{"missed_candidates": "none"}',
                                  '{"visible_count": -3}', '{"missed_candidates": [{"candidate_id": "a"}]}', '{"visible_count": "six"}'])
def test_malformed_answers_are_unusable(text):
    assert SV.parse_response(text, W, H, "xyxy_1000") is None


def test_code_fences_and_extra_keys_are_tolerated_and_prose_numbers_are_never_scraped():
    fenced = "```json\n" + answer([cand(1, [100, 100, 300, 400])]) + "\n```"
    assert len(SV.parse_response(fenced, W, H, "xyxy_1000").proposals) == 1
    assert SV.parse_response("The chicken is at 100 100 300 400.", W, H, "xyxy_1000") is None


def test_empty_candidate_list_is_a_valid_answer():
    p = SV.parse_response(answer([], count=3), W, H, "xyxy_1000")
    assert p.proposals == [] and p.visible_count == 3


def test_duplicate_ids_small_large_and_odd_shapes_are_rejected_with_reasons():
    text = answer([cand(1, [100, 100, 300, 400]), cand(1, [500, 100, 700, 400]), cand(3, [10, 10, 20, 20]),
                   cand(4, [0, 0, 1000, 1000]), cand(5, [100, 100, 900, 130])])
    p = SV.parse_response(text, W, H, "xyxy_1000")
    reasons = {r["candidate_id"]: r["reason"] for r in p.rejected}
    assert [x.candidate_id for x in p.proposals] == ["secondary_1"]
    assert reasons["secondary_1"] == "duplicate_id" and reasons["secondary_3"] == "too_small"
    assert reasons["secondary_4"] == "too_large" and reasons["secondary_5"] in ("too_small", "implausible_shape")


def test_the_candidate_cap_keeps_the_largest_and_reports_the_rest():
    cands = [cand(i, [i * 90, 100, i * 90 + 60 + i * 5, 300]) for i in range(1, 7)]
    p = SV.parse_response(answer(cands), W, H, "xyxy_1000", max_candidates=2)
    assert len(p.proposals) == 2 and sum(r["reason"] == "over_candidate_cap" for r in p.rejected) == 4


# ------------------------------------------------------------------------------------------------ prompt / scene
def test_prompt_lists_accepted_boxes_normalised_and_asks_for_structured_output_only():
    text = SV.build_prompt(SV.to_norm1000(box(100, 80, 300, 400), W, H) and [SV.to_norm1000(box(100, 80, 300, 400), W, H)])
    assert "[[100, 100, 300, 500]]" in text and "JSON only" in text and "scene_uncertain" in text
    assert "weight" not in text.lower() and "health" not in text.lower()
    assert "[y_min, x_min, y_max, x_max]" in SV.build_prompt([], "yxyx_1000")


def test_scene_is_resized_by_long_side_only_and_reports_the_sent_size():
    big = np.zeros((3000, 2000, 3), np.uint8)
    jpeg, sent = SV.encode_scene(big, max_side=1280)
    assert sent == (853, 1280) and jpeg[:2] == b"\xff\xd8"
    small, sent2 = SV.encode_scene(np.zeros((400, 300, 3), np.uint8), max_side=1280)
    assert sent2 == (300, 400)


# ------------------------------------------------------------------------------------------------ client
def ok_send(text, usage=(1200, 80)):
    calls = []

    def send(c, prompt, jpeg):
        calls.append((prompt, len(jpeg)))
        return text, usage[0], usage[1]
    send.calls = calls
    return send


def test_disabled_and_unconfigured_make_no_request(image):
    send = ok_send("{}")
    assert SV.localize(image, [], cfg(enabled=False), send=send).status == "disabled"
    assert SV.localize(image, [], cfg(mode="off"), send=send).status == "disabled"
    assert SV.localize(image, [], cfg(api_key=""), send=send).status == "not_configured"
    assert SV.localize(image, [], cfg(model=""), send=send).status == "not_configured"
    assert SV.localize(image, [], cfg(model="vendor/paid-model"), send=send).status == "not_configured"      # free-only guard
    assert send.calls == []


def test_success_reports_provider_usage_and_one_request(image):
    send = ok_send(answer([cand(1, [100, 100, 300, 400])]))
    loc = SV.localize(image, [box(500, 100, 700, 400)], cfg(model="vendor/ok:free"), send=send, budget=SV.DailyBudget())
    assert loc.ok and loc.usage["requests"] == 1 and loc.usage["prompt_tokens"] == 1200 and loc.usage["output_tokens"] == 80
    assert len(send.calls) == 1 and "[500, 125, 700, 500]" in send.calls[0][0]


@pytest.mark.parametrize("kind,status", [("quota", "quota"), ("quota_daily", "quota"), ("auth", "auth"), ("timeout", "timeout"),
                                         ("unsupported", "unsupported"), ("unavailable", "unavailable")])
def test_provider_failures_become_statuses_never_exceptions(image, kind, status):
    from ai.providers_errors import ProviderError

    def send(c, p, j):
        raise ProviderError(kind, "x")
    loc = SV.localize(image, [], cfg(model=f"vendor/fail-{kind}:free"), send=send, budget=SV.DailyBudget())
    assert loc.status == status and not loc.ok and loc.parsed is None


def test_malformed_answer_is_a_status_and_still_counts_its_tokens(image):
    loc = SV.localize(image, [], cfg(model="vendor/bad:free"), send=ok_send("six chickens"), budget=SV.DailyBudget())
    assert loc.status == "malformed" and loc.usage["prompt_tokens"] == 1200


def test_daily_budget_stops_requests_without_calling_the_provider(image):
    send, budget = ok_send(answer([])), SV.DailyBudget()
    c = cfg(model="vendor/budget:free", daily_budget=2)
    assert [SV.localize(image, [], c, send=send, budget=budget).status for _ in range(3)] == ["ok", "ok", "budget"]
    assert len(send.calls) == 2


def test_only_one_secondary_request_runs_at_a_time(image):
    assert SV._busy.acquire(blocking=False)
    try:
        assert SV.localize(image, [], cfg(model="vendor/busy:free"), send=ok_send(answer([])), budget=SV.DailyBudget()).status == "busy"
    finally:
        SV._busy.release()


def test_circuit_breaker_stops_repeating_a_failing_model(image):
    from ai.providers_errors import ProviderError
    n = {"calls": 0}

    def send(c, p, j):
        n["calls"] += 1
        raise ProviderError("auth", "HTTP 401")
    c = cfg(model="vendor/breaker:free")
    statuses = [SV.localize(image, [], c, send=send, budget=SV.DailyBudget()).status for _ in range(4)]
    assert statuses[0] == "auth" and "circuit_open" in statuses and n["calls"] < 4


def test_config_never_exposes_the_key_and_reuses_the_dedicated_vision_key(monkeypatch):
    for k in ("SECONDARY_VISION_API_KEY", "SECONDARY_VISION_MODEL"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("SECONDARY_VISION_ENABLED", "true")
    monkeypatch.setenv("OPENROUTER_VISION_API_KEY", "dedicated-key")
    monkeypatch.setenv("OPENROUTER_VISION_MODEL", "vendor/x:free")
    c = SV.load_config()
    assert c.api_key == "dedicated-key" and c.model == "vendor/x:free" and c.configured
    assert "dedicated-key" not in repr(c) and "dedicated-key" not in json.dumps(c.public())
    monkeypatch.setenv("SECONDARY_VISION_PROVIDER", "gemini")
    assert SV.load_config().bbox_format == "yxyx_1000"


def test_default_configuration_is_off(monkeypatch):
    for k in list(__import__("os").environ):
        if k.startswith("SECONDARY_VISION"):
            monkeypatch.delenv(k)
    assert SV.load_config().enabled is False and SV.load_config().configured is False


# ------------------------------------------------------------------------------------------------ recovery
def accepted_outcome(*boxes):
    o = OV.Outcome()
    for i, b in enumerate(boxes, 1):
        b.setdefault("candidate_id", f"detection-{i}")
        o.decisions.append(OV.CandidateDecision(b["candidate_id"], OV.VERIFIED_CHICKEN, "r", "local_classifier", b))
    return o


def recover(*a, **k):
    k.setdefault("mode", "always")          # these tests exercise what happens AFTER activation; activation has its own test
    return SR.recover(*a, **k)


def localizer_returning(*proposals, status="ok"):
    parsed = SV.Parsed(visible_count=len(proposals) + 1, scene_uncertain=False,
                       proposals=[SV.Proposal(f"secondary_{i}", p, "mostly_visible", []) for i, p in enumerate(proposals, 1)])

    def localize(image, known):
        localize.known = known
        return SV.Localization(status, parsed=parsed if status == "ok" else None, usage={"requests": 1, "prompt_tokens": 900, "output_tokens": 60})
    return localize


def px(x1, y1, x2, y2):
    return {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2)}


def stub_classifier(monkeypatch, score):
    monkeypatch.setattr(OV, "_crop_score", lambda img, b: score(b) if callable(score) else score)


def test_targeted_yolo_confirms_a_proposal_and_the_box_maps_back_to_the_original_photo(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)

    def detect(crop, params):                                  # the detector sees only the crop; reply in CROP coordinates
        return [box(20, 15, 190, 160, 0.72)]
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], P, localizer_returning(px(600, 300, 800, 500)),
                           detect=detect)
    new = out.accepted[-1]
    assert info["added"] == 1 and len(out.accepted) == 2 and info["proposals"][0]["result"] == "verified"
    assert new["recovery_source"] == SR.TARGETED and new["recovery_verified"] and new["confidence"] == 0.72
    assert new["confidence_source"] == "targeted_crop" and new["proposal_box"]["x1"] == 600.0       # proposal kept separately
    rx1 = SR.region_for(px(600, 300, 800, 500), W, H, P.secondary_crop_pad)[0]
    assert new["x1"] == rx1 + 20                                                                       # crop offset added back


def test_a_proposal_that_describes_an_accepted_chicken_is_never_added(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], P, localizer_returning(px(60, 110, 295, 390)),
                           detect=lambda c, p: [])
    assert info["added"] == 0 and info["proposals"][0]["result"] == "duplicate_of_existing" and len(out.accepted) == 1


def test_a_rejected_object_is_not_reproposed_by_the_secondary_model(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)
    o = accepted_outcome(box(50, 100, 300, 400))
    o.decisions.append(OV.CandidateDecision("detection-9", OV.NOT_CHICKEN, "barrel", "vision", box(600, 300, 800, 500)))
    out, info = recover(image, o, [], P, localizer_returning(px(605, 305, 795, 495)), detect=lambda c, p: [box(10, 10, 150, 150, .9)])
    assert info["added"] == 0 and len(out.accepted) == 1


def test_two_distinct_overlapping_chickens_are_not_merged(image):
    big = box(100, 100, 500, 500)
    assert not SR.is_duplicate(px(380, 150, 600, 480), [big], P)                  # overlapping neighbour
    assert SR.is_duplicate(px(110, 110, 490, 490), [big], P)                      # same bird


def test_equipment_the_validator_does_not_recognise_is_not_added(image, monkeypatch):
    stub_classifier(monkeypatch, 0.05)                                            # classifier does not recognise it; no provider verifier
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], P, localizer_returning(px(600, 300, 800, 500)),
                           detect=lambda c, p: [box(20, 15, 190, 160, 0.9)])
    assert info["added"] == 0 and len(out.accepted) == 1 and info["proposals"][0]["result"] == "not_verified"
    assert not out.unresolved                                                    # an unverified recovery never blocks the scan


def test_no_targeted_box_and_vision_only_off_adds_nothing(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], P, localizer_returning(px(600, 300, 800, 500)),
                           detect=lambda c, p: [])
    assert info["added"] == 0 and info["proposals"][0]["result"] == "no_detector_box"


def test_vision_only_recovery_is_experimental_verified_and_never_gets_a_fabricated_score(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)
    params = dataclasses.replace(P, secondary_vision_only=True)
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], params, localizer_returning(px(600, 300, 800, 500)),
                           detect=lambda c, p: [], segment=lambda img, boxes: [None])
    new = out.accepted[-1]
    assert info["added"] == 1 and new["recovery_source"] == SR.VISION_ONLY and new["confidence_source"] == "none"
    d = validate_detections([new], W, H, {"available": False}, P, group=True)[0]
    assert d["confidence"] is None and d["validation_status"] == READY and d["detection_source"] == SR.VISION_ONLY
    assert d["recovery"]["proposal_box"]["x1"] == 600.0 and d["recovery"]["confidence_source"] == "none"


def test_vision_only_candidate_the_classifier_cannot_verify_is_dropped(image, monkeypatch):
    stub_classifier(monkeypatch, None)                                           # classifier unavailable
    params = dataclasses.replace(P, secondary_vision_only=True)
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], params, localizer_returning(px(600, 300, 800, 500)),
                           detect=lambda c, p: [], segment=lambda img, boxes: [None])
    assert info["added"] == 0 and len(out.accepted) == 1


def test_the_provider_chain_verifier_is_used_only_when_explicitly_enabled(image, monkeypatch):
    stub_classifier(monkeypatch, 0.1)
    asked = []

    def ask(jpeg, prompt, parse):
        asked.append(prompt)
        return None
    recover(image, accepted_outcome(box(50, 100, 300, 400)), [], P, localizer_returning(px(600, 300, 800, 500)), ask=ask,
               detect=lambda c, p: [box(20, 15, 190, 160, 0.9)])
    assert asked == []
    recover(image, accepted_outcome(box(50, 100, 300, 400)), [], dataclasses.replace(P, secondary_verify_with_chain=True),
               localizer_returning(px(600, 300, 800, 500)), ask=ask, detect=lambda c, p: [box(20, 15, 190, 160, 0.9)])
    assert len(asked) == 1


@pytest.mark.parametrize("status", ["quota", "timeout", "auth", "malformed", "unavailable", "disabled", "budget", "busy"])
def test_provider_failure_keeps_the_local_detections_untouched(image, status):
    o = accepted_outcome(box(50, 100, 300, 400), box(500, 100, 700, 400))
    out, info = recover(image, o, [], P, localizer_returning(status=status), detect=lambda c, p: pytest.fail("no detector call"))
    assert len(out.accepted) == 2 and info["added"] == 0 and info["status"] == status and info["activated"] is True


def test_a_localizer_that_raises_never_breaks_the_scan(image):
    def boom(img, known):
        raise RuntimeError("secret-bearing text must not leak")
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400), box(500, 100, 700, 400)), [], P, boom)
    assert len(out.accepted) == 2 and info["status"] == "error" and "secret" not in json.dumps(info)


def test_the_models_count_never_adds_a_chicken(image):
    parsed = SV.Parsed(visible_count=6, scene_uncertain=False, proposals=[])
    loc = lambda img, known: SV.Localization("ok", parsed=parsed)       # noqa: E731
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400), box(500, 100, 700, 400)), [], P, loc)
    assert len(out.accepted) == 2 and info["added"] == 0 and info["advisory_visible_count"] == 6


def test_activation_modes():
    o2, o1 = accepted_outcome(box(50, 100, 300, 400), box(500, 100, 700, 400)), accepted_outcome(box(50, 100, 300, 400))
    assert SR.activation("off", o2, [], None, None, P) == []
    assert SR.activation("always", o1, [], None, None, P) == ["group_verification_mode"]
    assert SR.activation("adaptive", o1, [], None, None, P) == []                                     # a lone chicken: no call
    assert SR.activation("adaptive", o2, [], None, None, P) == ["group_photo_coverage_unverified"]
    assert "weak_candidate_unverified" in SR.activation("adaptive", o1, [], None, {"not_verified": 1}, P)
    assert "recovery_unresolved" in SR.activation("adaptive", o1, [], {"unresolved": ["weak_candidates"]}, None, P)
    over = accepted_outcome(*[box(i * 100, 10, i * 100 + 80, 90) for i in range(7)])
    assert SR.activation("always", over, [], None, None, P) == []                                     # already over the limit


def test_at_most_the_configured_number_of_proposals_is_examined(image, monkeypatch):
    stub_classifier(monkeypatch, 0.95)
    params = dataclasses.replace(P, secondary_max_candidates=1)
    props = [px(600, 100, 750, 250), px(600, 400, 750, 550)]
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], params, localizer_returning(*props),
                           detect=lambda c, p: [box(10, 10, 140, 140, .9)])
    assert info["added"] == 1 and [r["result"] for r in info["proposals"]][1] == "over_candidate_cap"   # reported, never examined


def test_provenance_is_internal_only_and_primary_detections_are_unchanged():
    d = validate_detections([box(50, 100, 300, 400)], W, H, {"available": False}, P, group=True)[0]
    assert d["detection_source"] == "primary_yolo" and d["recovery"] is None and d["confidence"] == 0.9
    w = validate_detections([box(50, 100, 300, 400, .38, weak_verified=True)], W, H, {"available": False}, P, group=True)[0]
    assert w["detection_source"] == "weak_candidate_recovery"


def test_disabled_secondary_vision_leaves_the_pipeline_identical(monkeypatch):
    """No localizer = stage never runs: the audit says so and the detection list is whatever the existing stages produced."""
    from scan_cv.pipeline import analyze
    import cv2
    img = np.random.default_rng(1).integers(0, 255, (640, 800, 3), dtype=np.uint8)
    jpeg = cv2.imencode(".jpg", img)[1].tobytes()
    monkeypatch.setattr("scan_cv.pipeline.detect", lambda image, params: [])
    r = analyze(jpeg, "multiple", enhanced=False, verifier=lambda b: None, object_verifier=lambda *a: None)
    sv = r["count_audit"]["secondary_vision"]
    assert sv["activated"] is False and sv["skip_reason"] == "disabled" and sv["added"] == 0


# ------------------------------------------------------------------------------------------------ TTA
from scan_cv import tta as TTA  # noqa: E402


@pytest.mark.parametrize("name", TTA.TRANSFORMS)
def test_every_tta_transform_maps_a_box_back_exactly(name):
    """Draw a rectangle, transform the picture, find the rectangle in the transformed picture, map it back: must match."""
    import cv2
    w, h = 400, 300
    img = np.zeros((h, w, 3), np.uint8)
    cv2.rectangle(img, (60, 40), (179, 129), (255, 255, 255), -1)             # x 60..180, y 40..130
    t = TTA._FORWARD[name](img)
    ys, xs = np.nonzero(t[:, :, 0])
    found = {"x1": float(xs.min()), "y1": float(ys.min()), "x2": float(xs.max() + 1), "y2": float(ys.max() + 1)}
    back = TTA.map_back(found, name, w, h)
    assert [round(back[k]) for k in ("x1", "y1", "x2", "y2")] == [60, 40, 180, 130]


def test_tta_weak_boxes_need_a_second_transform_and_decided_boxes_are_dropped():
    known = [box(50, 100, 300, 400)]
    strong = box(600, 300, 800, 500, 0.7, tta_transform="rot90ccw")
    lone_weak = box(100, 600, 250, 750, 0.3, tta_transform="rot180")
    pair_a, pair_b = box(700, 600, 900, 780, 0.3, tta_transform="rot90cw"), box(705, 605, 905, 785, 0.32, tta_transform="hflip")
    dup_of_known = box(55, 105, 295, 395, 0.9, tta_transform="rot180")
    ident = lambda boxes, params: boxes                                           # noqa: E731
    out = TTA.candidates([strong, lone_weak, pair_a, pair_b, dup_of_known], known, P, merge=ident)
    xs = sorted(int(b["x1"]) for b in out)
    assert 600 in xs and 100 not in xs and 55 not in xs and any(x >= 700 for x in xs)


def test_tta_recovery_adds_only_verified_boxes_and_marks_provenance(image, monkeypatch):
    stub_classifier(monkeypatch, lambda b: 0.95 if b["x1"] > 500 else 0.05)
    calls = []

    def detect(img, params):
        calls.append(img.shape)
        return [box(10, 10, 60, 60, 0.8)] if len(calls) == 1 else []
    out, info = TTA.recover(image, accepted_outcome(box(50, 100, 300, 400)), P, detect=detect, merge=lambda b, p: b)
    assert info["ran"] and len(calls) == 4 and calls[0] == (W, H, 3)             # a 90 degree pass sees the rotated shape
    assert info["added"] in (0, 1)
    for b in out.accepted[1:]:
        assert b["recovery_source"] == "tta_recovery" and b["recovery_verified"] and b["confidence_source"] == "tta_pass"


def test_tta_detector_failure_leaves_the_scan_untouched(image):
    def boom(img, params):
        raise RuntimeError("model down")
    o = accepted_outcome(box(50, 100, 300, 400))
    out, info = TTA.recover(image, o, P, detect=boom)
    assert out is o and info["error"] is True and len(out.accepted) == 1


def test_tta_is_off_by_default():
    assert ScanParams().tta_enabled is False and ScanParams().secondary_vision_only is False and ScanParams().secondary_verify_with_chain is False


# ------------------------------------------------------------------------------------------------ audit: why it did not run
@pytest.mark.parametrize("env,code", [
    ({}, "disabled"),
    ({"SECONDARY_VISION_ENABLED": "true", "SECONDARY_VISION_MODE": "off"}, "mode_off"),
    ({"SECONDARY_VISION_ENABLED": "true", "SECONDARY_VISION_API_KEY": "", "OPENROUTER_VISION_API_KEY": ""}, "missing_key"),
    ({"SECONDARY_VISION_ENABLED": "true", "SECONDARY_VISION_API_KEY": "k", "SECONDARY_VISION_MODEL": "",
      "OPENROUTER_VISION_MODEL": ""}, "missing_model"),
])
def test_skip_reason_names_the_configuration_gap(monkeypatch, env, code):
    from services.scan_validation_service import secondary_skip_reason
    for k in ("SECONDARY_VISION_ENABLED", "SECONDARY_VISION_MODE", "SECONDARY_VISION_API_KEY", "OPENROUTER_VISION_API_KEY",
              "SECONDARY_VISION_MODEL", "OPENROUTER_VISION_MODEL"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    assert secondary_skip_reason() == code


def test_a_single_chicken_scan_records_why_the_whole_scene_look_was_skipped(monkeypatch):
    from scan_cv.pipeline import analyze
    import cv2
    img = np.random.default_rng(2).integers(0, 255, (640, 800, 3), dtype=np.uint8)
    jpeg = cv2.imencode(".jpg", img)[1].tobytes()
    monkeypatch.setattr("scan_cv.pipeline.detect", lambda image, params: [])
    r = analyze(jpeg, "single", verifier=lambda b: None, object_verifier=lambda *a: None,
                secondary_localizer=lambda image, known: None)
    assert r["count_audit"]["secondary_vision"]["skip_reason"] == "single_chicken_scan"


def test_repeats_of_accepted_chickens_do_not_use_up_the_proposal_cap(image, monkeypatch):
    """Measured live: the model repeated accepted birds and the cap kept those, dropping the genuinely missed ones."""
    stub_classifier(monkeypatch, 0.95)
    params = dataclasses.replace(P, secondary_max_candidates=1)
    repeat = px(50, 100, 300, 400)                                  # the accepted chicken again
    missed = px(600, 100, 750, 250)
    out, info = recover(image, accepted_outcome(box(50, 100, 300, 400)), [], params, localizer_returning(repeat, missed),
                        detect=lambda c, p: [box(10, 10, 140, 140, .9)])
    assert [r["result"] for r in info["proposals"]][0] == "duplicate_of_existing"
    assert info["added"] == 1


def test_a_reply_that_used_the_whole_output_budget_is_reported_as_truncated(image):
    cfg = SV.SecondaryConfig(enabled=True, api_key="k", model="x/y:free", max_output_tokens=512)
    loc = SV.localize(image, [], cfg, send=lambda c, p, j: ("", 1583, 512), budget=SV.DailyBudget())
    assert loc.status == "truncated" and loc.usage["output_tokens"] == 512


def test_reasoning_is_switched_off_for_the_openrouter_request_by_default(monkeypatch):
    seen = {}
    class Fake:
        def __init__(self, pc): seen["extra"] = pc.extra_body_json
        def complete(self, **kw):
            class R: text, prompt_tokens, output_tokens = "{}", 1, 1
            return R
    monkeypatch.setattr("ai.providers.ChatCompletionsProvider", Fake)
    SV._send_openrouter(SV.SecondaryConfig(enabled=True, api_key="k", model="x/y:free"), "p", b"j")
    assert json.loads(seen["extra"]) == {"reasoning": {"enabled": False}}
    SV._send_openrouter(SV.SecondaryConfig(enabled=True, api_key="k", model="x/y:free", reasoning="default"), "p", b"j")
    assert seen["extra"] == ""

