"""Independence of individual assessments: selective retry and failure isolation."""
from types import SimpleNamespace

from sqlalchemy import Column, Integer, create_engine
from sqlalchemy.orm import Session, declarative_base

from services import individual_assessment as ia


def obs(weight=None, visible=True, usable=True):
    o = SimpleNamespace(visual_weight_kg=weight, chicken_visible=visible, image_quality=SimpleNamespace(usable=usable))
    o.model_copy = lambda update: SimpleNamespace(**{**o.__dict__, **update, "model_copy": o.model_copy})
    return o


def chick(i, status="READY"):
    return SimpleNamespace(id=i, tracking_id=i, validation_status=status)


def test_only_missing_results_are_retried_and_alignment_is_kept():
    seen = []

    def observe(crops, notes=None):
        seen.append(list(crops))
        return [obs(2.0) for _ in crops], {"requests": 1}

    observations = [obs(1.5), None, obs(None), obs(None, usable=False), obs(None)]      # c1 proves the model CAN weigh
    chickens = [chick(1), chick(2), chick(3), chick(4), chick(5, "TOO_FAR")]
    usage = ia.retry_missing_observations(observe, ["c1", "c2", "c3", "c4", "c5"], [None] * 5, observations, chickens)
    assert seen == [["c2", "c3"]]                       # not c1 (has weight), not c4 (unusable image), not c5 (not eligible)
    assert observations[0].visual_weight_kg == 1.5      # untouched
    assert observations[1].visual_weight_kg == 2.0 and observations[2].visual_weight_kg == 2.0
    assert observations[3].visual_weight_kg is None and observations[4].visual_weight_kg is None
    assert usage == {"requested": 2, "recovered": 2, "requests": 1, "recovered_indices": [1, 2], "requested_indices": [1, 2]}


def test_a_misaligned_or_failed_retry_invents_nothing():
    observations = [None, obs(None), obs(1.0)]
    ia.retry_missing_observations(lambda c, n=None: ([obs(2.0)], {}), ["a", "b", "c"], [None] * 3, observations, [chick(1), chick(2), chick(3)])
    assert observations[0] is None and observations[1].visual_weight_kg is None

    def boom(c, n=None):
        raise RuntimeError("provider down")
    assert ia.retry_missing_observations(boom, ["a"], [None], [None], [chick(1)])["recovered"] == 0


def test_nothing_to_retry_makes_no_request():
    called = []
    ia.retry_missing_observations(lambda c, n=None: called.append(1), ["a"], [None], [obs(1.0)], [chick(1)])
    assert called == []


Base = declarative_base()


class Row(Base):
    __tablename__ = "rows"
    id = Column(Integer, primary_key=True)


def test_one_failing_chicken_does_not_discard_the_others():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        def finalize(chicken):
            db.add(Row(id=chicken.id))
            db.flush()
            if chicken.id == 2:
                raise ValueError("bad crop")
            return {"detected_chicken_id": chicken.id}

        chickens = [chick(1), chick(2), chick(3)]
        results, failures = ia.finalize_isolated(db, finalize, [(c, (c,)) for c in chickens])
        db.commit()
        assert [r["detected_chicken_id"] for r in results] == [1, 3]
        assert [f["detected_chicken_id"] for f in failures] == [2] and failures[0]["reason_code"] == "ASSESSMENT_FAILED"
        assert sorted(r.id for r in db.query(Row).all()) == [1, 3]      # chicken 2's partial rows rolled back


def test_no_paid_retry_when_the_model_gave_no_weight_for_any_bird():
    called = []
    ia.retry_missing_observations(lambda c, n=None: called.append(1), ["a", "b"], [None, None], [obs(None), obs(None)], [chick(1), chick(2)])
    assert called == []


# ---------------------------------------------------------------- assess_verified_chicken (shared per-chicken step)
def _screening(guess=None, unavailable=False, status="NO_VISIBLE_ABNORMALITIES"):
    return {"status": status, "reasons": [], "provider_unavailable": unavailable, "visual_weight_kg": guess,
            "image_quality": {"usable": True}}


def _ctx(status="READY", guess=2.0, unavailable=False, enabled=True, eligibility="ELIGIBLE"):
    c = SimpleNamespace(id=7, validation_status=status, weight_eligibility=eligibility, mask_features=None, validation_message="")
    return ia.ChickenContext(chicken=c, crop=b"x", angle="FRONT", observation=None,
                             screening=_screening(guess, unavailable), visual_weight_enabled=enabled)


def test_a_ready_chicken_with_a_vision_weight_is_eligible_and_keyed_by_its_stable_id():
    a = ia.assess_verified_chicken(_ctx())
    assert a.chicken_id == 7 and a.insights == {"estimated_weight": 2.0, "weight_confidence": None}
    assert a.eligibility["visual_weight"]["eligible"] and a.eligibility["object_verified"] and a.eligibility["counted"]
    assert a.eligibility["calibrated_geometry"] is True and a.eligibility["health"] is True


def test_each_chicken_is_judged_alone_so_one_unreadable_bird_cannot_block_another():
    good, bad = ia.assess_verified_chicken(_ctx(guess=2.1)), ia.assess_verified_chicken(_ctx(guess=None))
    assert good.insights is not None and bad.insights is None
    assert bad.eligibility["visual_weight"]["reason"] == "VISION_NO_WEIGHT_RETURNED"


def test_a_cut_off_bird_gets_no_visual_weight_but_keeps_health_and_geometry_flags_separate():
    a = ia.assess_verified_chicken(_ctx(status="PARTIALLY_VISIBLE", eligibility="INELIGIBLE"))
    assert a.insights is None and a.eligibility["visual_weight"]["reason"] == "DETECTION_NOT_READY"
    assert a.eligibility["calibrated_geometry"] is False and a.eligibility["health"] is False


def test_a_provider_outage_is_reported_as_such_not_as_a_missing_weight():
    a = ia.assess_verified_chicken(_ctx(guess=None, unavailable=True))
    assert a.eligibility["visual_weight"]["reason"] == "VISION_PROVIDER_UNAVAILABLE" and a.classification["model_used"] == "n/a"


def test_disabling_the_visual_estimate_is_reported_and_never_invents_a_weight():
    a = ia.assess_verified_chicken(_ctx(enabled=False))
    assert a.insights is None and a.eligibility["visual_weight"]["reason"] == "VISUAL_WEIGHT_DISABLED"


def test_the_small_frame_relaxation_is_off_by_default_and_only_ever_applies_to_too_far(monkeypatch):
    from utils.user_messages import SCAN_MESSAGES
    def ctx(status, message, side):
        c = SimpleNamespace(id=1, validation_status=status, validation_message=message[:255], weight_eligibility="INELIGIBLE",
                            mask_features=None, bounding_box_width=side, bounding_box_height=side)
        return ia.ChickenContext(chicken=c, crop=b"x", angle="FRONT", observation=None, screening=_screening(2.0))
    monkeypatch.delenv("SCAN_VISUAL_WEIGHT_MIN_CROP_PX", raising=False)
    assert ia.assess_verified_chicken(ctx("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_FAR"], 300)).insights is None
    monkeypatch.setenv("SCAN_VISUAL_WEIGHT_MIN_CROP_PX", "150")
    assert ia.assess_verified_chicken(ctx("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_FAR"], 300)).insights is not None
    assert ia.assess_verified_chicken(ctx("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_FAR"], 100)).insights is None      # crop too small
    assert ia.assess_verified_chicken(ctx("INSUFFICIENT_FRAMING", SCAN_MESSAGES["TOO_CLOSE"], 300)).insights is None    # too close
    assert ia.assess_verified_chicken(ctx("PARTIALLY_VISIBLE", "x", 300)).insights is None                              # cut off
    assert ia.assess_verified_chicken(ctx("OBSTRUCTED", "x", 300)).insights is None
