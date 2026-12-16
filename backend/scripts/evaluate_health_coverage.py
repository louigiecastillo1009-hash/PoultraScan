"""Health screening rules: OLD (strict) vs NEW (partial coverage + one bounded recovery), on CONSTRUCTED observations. Offline.

No photo, no provider, no quota. Each case is a hand-built model answer (region ratings + signs) with the outcome a careful person would
expect, defined BY CONSTRUCTION. This measures how the RULES behave (fewer needless "retake" results without unsupported "healthy"
ones); it is not a measurement of real-world disease detection and must not be quoted as accuracy.

Usage (from backend/):  python scripts/evaluate_health_coverage.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from schemas.analysis_schema import ChickenObservation  # noqa: E402
from services import health_engine  # noqa: E402
from services.health_engine import screen_chicken  # noqa: E402
from services.individual_assessment import recover_unresolved_health  # noqa: E402
from services.knowledge_loader import load_knowledge  # noqa: E402

ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]
V, P, N = "VISIBLE", "PARTLY_VISIBLE", "NOT_VISIBLE"


def case(name, expect, visible=(), partly=(), signs=(), usable=True, blurry=False, second=None):
    """expect: HEALTHY | NOT_HEALTHY | RETAKE  (what the case SHOULD yield). second: the observation a wider re-look would return."""
    def build(vis, par, sg, **q):
        return ChickenObservation.model_validate({
            "chicken_visible": True, "image_quality": {"usable": q.get("usable", True), "blurry": q.get("blurry", False)},
            "regions": {r: (V if r in vis else P if r in par else N) for r in ALL},
            "observations": [{"region": r, "symptom": s, "status": "OBSERVED", "evidence": "x"} for r, s in sg]})
    first = build(visible, partly, signs, usable=usable, blurry=blurry)
    return {"name": name, "expect": expect, "obs": first, "second": build(*second) if second else None}


FULL = ALL
CASES = [
    case("clear chicken, no abnormality", "HEALTHY", visible=FULL),
    case("clear chicken, visible wound", "NOT_HEALTHY", visible=FULL, signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING")]),
    case("clear chicken, swollen eye", "NOT_HEALTHY", visible=FULL, signs=[("eyes", "EYE_SWOLLEN_OR_CLOSED")]),
    case("clear chicken, feather loss", "NOT_HEALTHY", visible=FULL, signs=[("feathers", "FEATHER_LOSS_OR_DAMAGE")]),
    case("from above, back and wings seen, head partly", "HEALTHY", visible=["feathers", "wings", "posture"], partly=["skin", "head"]),
    case("from above, wound on the back (skin partly seen)", "NOT_HEALTHY", visible=["feathers", "wings", "posture"], partly=["skin", "head"], signs=[("skin", "SKIN_WOUNDS_OR_BLEEDING")]),
    case("facing away, legs seen", "HEALTHY", visible=["feathers", "wings", "legs"], partly=["posture"]),
    case("legs partly hidden by another bird", "HEALTHY", visible=["head", "eyes", "comb", "feathers"], partly=["legs", "feet"]),
    case("head turned down", "HEALTHY", visible=["feathers", "wings", "posture", "legs"], partly=["head"]),
    case("group photo, small bird, only back seen", "RETAKE", visible=["feathers"]),
    case("group photo, only one corner of the bird", "RETAKE", visible=["feathers", "wings"], partly=["skin"]),
    case("blurry photo", "RETAKE", visible=FULL, blurry=True),
    case("tight crop clipped the head: wider look is clear", "HEALTHY", visible=["feathers"], second=(FULL, (), ())),
    case("tight crop clipped the head: wider look shows a wound", "NOT_HEALTHY", visible=["feathers"], second=(FULL, (), [("skin", "SKIN_WOUNDS_OR_BLEEDING")])),
    case("tight crop, wider look still too little", "RETAKE", visible=["feathers"], second=(["feathers"], (), ())),
    case("nothing rated at all (response fields missing)", "HEALTHY", visible=(), second=(FULL, (), ())),
    case("blurry, wider look still blurry", "RETAKE", visible=FULL, blurry=True),
]
MAP = {"NO_VISIBLE_ABNORMALITIES": "HEALTHY", "POSSIBLE_VISIBLE_ABNORMALITIES": "NOT_HEALTHY",
       "FURTHER_EXAMINATION_RECOMMENDED": "NOT_HEALTHY", "URGENT_VET_ASSESSMENT": "NOT_HEALTHY",
       "INSUFFICIENT_VISUAL_EVIDENCE": "RETAKE", "RESCAN_REQUIRED": "RETAKE"}


def run(strict: bool, recover: bool):
    kb = load_knowledge()
    kb = kb.model_copy(update={"rules": kb.rules.model_copy(update={"allow_partial_coverage": not strict})})
    original = health_engine.load_knowledge
    health_engine.load_knowledge = lambda: kb
    try:
        observations = [c["obs"] for c in CASES]
        screenings = [screen_chicken(o, kb=kb) for o in observations]
        usage = {"requests": 0, "resolved": 0}
        if recover:
            for start in range(0, len(CASES), 6):          # one scan holds at most 6 chickens; recovery is per scan
                group = range(start, min(start + 6, len(CASES)))
                obs_g = [observations[i] for i in group]
                scr_g = [screenings[i] for i in group]
                seconds = [CASES[i]["second"] for i in group]
                wanted = [k for k, s_ in enumerate(scr_g) if s_["status"] in ("INSUFFICIENT_VISUAL_EVIDENCE", "RESCAN_REQUIRED")]
                u = recover_unresolved_health(lambda crops, w=wanted, sec=seconds: ([sec[k] for k in w[:len(crops)]], {"requests": 1}),
                                              lambda i: b"", obs_g, scr_g, lambda o: screen_chicken(o, kb=kb))
                for k, i in enumerate(group):
                    screenings[i] = scr_g[k]
                usage = {"requests": usage["requests"] + u["requests"], "resolved": usage["resolved"] + u["resolved"]}
        return [MAP[s["status"]] for s in screenings], usage
    finally:
        health_engine.load_knowledge = original


def summarise(label, got, usage):
    n = len(CASES)
    counts = {k: got.count(k) for k in ("HEALTHY", "NOT_HEALTHY", "RETAKE")}
    unsupported = sum(1 for g, c in zip(got, CASES) if g == "HEALTHY" and c["expect"] != "HEALTHY")
    missed = sum(1 for g, c in zip(got, CASES) if g == "RETAKE" and c["expect"] != "RETAKE")
    wrong = sum(1 for g, c in zip(got, CASES) if g != c["expect"])
    print(f"{label:34} healthy={counts['HEALTHY']:2} not_healthy={counts['NOT_HEALTHY']:2} retake={counts['RETAKE']:2} | "
          f"needless retake={missed:2} unsupported healthy={unsupported} wrong={wrong}/{n} | extra requests={usage.get('requests', 0)} recovered={usage.get('resolved', 0)}")
    return wrong


if __name__ == "__main__":
    print(f"{len(CASES)} constructed cases (offline, mocked answers; NOT real-world accuracy)\n")
    a = run(strict=True, recover=False)
    b = run(strict=False, recover=False)
    c = run(strict=False, recover=True)
    summarise("OLD rules (strict, no recovery)", *a)
    summarise("NEW rules (partial coverage)", *b)
    summarise("NEW rules + bounded recovery", *c)
    print("\nper case (old -> new+recovery):")
    for case_, o, n in zip(CASES, a[0], c[0]):
        flag = "" if n == case_["expect"] else "   <-- differs from expected"
        print(f"  {case_['name'][:58]:58} expect={case_['expect']:11} old={o:11} new={n:11}{flag}")
