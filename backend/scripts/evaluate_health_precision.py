"""False-positive / false-negative behaviour of the health RULES, before vs after the evidence-qualifier refinement. Offline.

No photo, no provider, no quota. Every case is a hand-built vision-model answer with a label ("this bird is healthy" / "this bird
has a visible abnormality") fixed BY CONSTRUCTION. Two answers are built for each bird:
  * OLD-STYLE: what the previous prompt asked for (no qualifiers), so a shadow or a resting posture is simply reported as a sign;
  * NEW-STYLE: what a model that follows the new prompt would say (it names the ordinary cause / says it is not clearly visible).
The engine is the same for both; the old answers behave exactly as before because an answer without qualifiers is judged as before.

This measures how the RULES treat evidence. It is NOT real-world accuracy: it cannot say how often the live vision model sets the
qualifiers correctly, and the labels are not veterinary findings. Do not quote these numbers as accuracy.

Usage (from backend/):  python scripts/evaluate_health_precision.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from schemas.analysis_schema import ChickenObservation  # noqa: E402
from services.health_engine import screen_chicken  # noqa: E402
from services.individual_assessment import recover_unresolved_health  # noqa: E402

ALL = ["head", "eyes", "comb", "wattles", "beak", "nostrils", "feathers", "wings", "skin", "legs", "feet", "posture"]


def bird(*signs, posture="standing"):
    return ChickenObservation.model_validate({
        "chicken_visible": True, "image_quality": {"usable": True, "blurry": False}, "scene": {"posture": posture},
        "regions": {r: "VISIBLE" for r in ALL},
        "observations": [{"region": r, "symptom": s, "status": "OBSERVED", "evidence": "x", **q} for r, s, q in signs]})


S = lambda region, symptom, **q: (region, symptom, q)          # noqa: E731
CLEAN = bird()
# label H = healthy-looking, U = visible abnormality.  (name, label, old-style answer, new-style answer, mocked wider second look)
CASES = [
    ("standing normally, nothing wrong", "H", CLEAN, CLEAN, None),
    ("resting, feathers fluffed", "H", bird(S("feathers", "FEATHERS_RUFFLED"), posture="resting"),
     bird(S("feathers", "FEATHERS_RUFFLED", normal_cause="resting_posture"), posture="resting"), None),
    ("head turned down", "H", bird(S("head", "TORTICOLLIS")),
     bird(S("head", "TORTICOLLIS", normal_cause="resting_posture", clearly_visible=False)), CLEAN),
    ("ordinary uneven feathers, from above", "H", bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", normal_cause="normal_feathers")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", normal_cause="normal_feathers"))),
    ("natural pink skin between feathers", "H", bird(S("skin", "SKIN_DERMATITIS_OR_SCALING")),
     bird(S("skin", "SKIN_DERMATITIS_OR_SCALING", normal_cause="normal_skin")),
     bird(S("skin", "SKIN_DERMATITIS_OR_SCALING", normal_cause="normal_skin"))),
    ("dirt on the feathers", "H", bird(S("feathers", "SOILED_VENT_FEATHERS")),
     bird(S("feathers", "SOILED_VENT_FEATHERS", normal_cause="dirt")), None),
    ("pale comb under uneven lighting", "H", bird(S("comb", "COMB_WATTLE_PALE")),
     bird(S("comb", "COMB_WATTLE_PALE", normal_cause="lighting")), None),
    ("shadow under the wing read as a wound", "H", bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING")),
     bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", normal_cause="shadow", clearly_visible=False)), CLEAN),
    ("a neighbour's wound inside the crop", "H", bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING")),
     bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", on_target=False)), None),
    ("healthy but light (below market weight)", "H", CLEAN, CLEAN, None),
    ("clearly visible open wound", "U", bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING")), bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", clearly_visible=True, on_target=True)), None),
    ("visible bleeding", "U", bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING")), bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", clearly_visible=True)), None),
    ("swollen, closed eye", "U", bird(S("eyes", "EYE_SWOLLEN_OR_CLOSED")), bird(S("eyes", "EYE_SWOLLEN_OR_CLOSED", clearly_visible=True)), None),
    ("marked facial swelling", "U", bird(S("head", "FACE_OR_HEAD_SWELLING")), bird(S("head", "FACE_OR_HEAD_SWELLING", clearly_visible=True)), None),
    ("severe feather loss with skin damage", "U", bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE"), S("skin", "SKIN_CRUSTING_OR_SCABBING")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", clearly_visible=True), S("skin", "SKIN_CRUSTING_OR_SCABBING", clearly_visible=True)), None),
    ("severe feather loss, clearly visible", "U", bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", clearly_visible=True)), None),
    ("drooping wing", "U", bird(S("wings", "WING_DROOP_OR_PARALYSIS")), bird(S("wings", "WING_DROOP_OR_PARALYSIS", clearly_visible=True)), None),
    ("real wound the model wrongly blames on a shadow", "U", bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING")),
     bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", normal_cause="shadow")), bird(S("skin", "SKIN_WOUNDS_OR_BLEEDING", clearly_visible=True))),
    ("real feather loss called normal, wider look sees it", "U", bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", normal_cause="normal_feathers")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", clearly_visible=True))),
    ("KNOWN LIMIT: real feather loss called normal on BOTH looks", "U", bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", normal_cause="normal_feathers")),
     bird(S("feathers", "FEATHER_LOSS_OR_DAMAGE", normal_cause="normal_feathers"))),
]
OUTCOME = {"HEALTHY": "H", "NOT_HEALTHY": "U", "INSUFFICIENT_EVIDENCE": "?"}


def run(column: str, second_look: bool):
    answers = [c[2] if column == "old" else c[3] for c in CASES]
    screenings = [screen_chicken(a) for a in answers]
    requests = 0
    if second_look:
        for start in range(0, len(CASES), 6):                       # one scan holds at most 6 chickens; recovery is per scan
            group = range(start, min(start + 6, len(CASES)))
            ans_g, scr_g = [answers[i] for i in group], [screenings[i] for i in group]
            wanted = [k for k, s in enumerate(scr_g) if s["health_status"] == "INSUFFICIENT_EVIDENCE"]
            seconds = [CASES[start + k][4] for k in wanted]
            if wanted:
                usage = recover_unresolved_health(lambda crops, sec=seconds: ([s for s in sec[:len(crops)]], {"requests": 1}),
                                                  lambda i: b"", ans_g, scr_g, lambda o: screen_chicken(o, second_look=True))
                requests += usage["requests"]
            for k, i in enumerate(group):
                screenings[i] = scr_g[k]
    return [OUTCOME[s["health_status"]] for s in screenings], requests


def metrics(got):
    labels = [c[1] for c in CASES]
    tp = sum(g == "U" and l == "U" for g, l in zip(got, labels))
    tn = sum(g == "H" and l == "H" for g, l in zip(got, labels))
    fp = sum(g == "U" and l == "H" for g, l in zip(got, labels))
    fn = sum(g == "H" and l == "U" for g, l in zip(got, labels))
    ins = sum(g == "?" for g in got)
    positives, negatives = labels.count("U"), labels.count("H")
    ratio = lambda a, b: f"{a / b:.2f}" if b else "n/a"          # noqa: E731
    return dict(TP=tp, TN=tn, FP=fp, FN=fn, insufficient=ins, precision=ratio(tp, tp + fp), recall=ratio(tp, positives),
                specificity=ratio(tn, negatives), false_positive_rate=ratio(fp, negatives))


if __name__ == "__main__":
    n, pos = len(CASES), sum(c[1] == "U" for c in CASES)
    print(f"{n} constructed cases ({pos} with a visible abnormality, {n - pos} healthy-looking). Offline, mocked answers. NOT real-world accuracy.")
    print("Insufficient-evidence cases are counted as NOT detected / NOT cleared: nothing is excluded to flatter a metric.\n")
    columns = [("OLD rules, old-style answers", run("old", False)), ("NEW rules, new-style answers", run("new", False)),
               ("NEW + one wider second look", run("new", True))]
    for name, (got, requests) in columns:
        print(f"{name:32}", metrics(got), f"| extra requests={requests}")
    print("\nper case (label | old -> new -> new + second look):")
    olds, news, seconds = (c[1][0] for c in columns)
    for case, o, nw, sl in zip(CASES, olds, news, seconds):
        print(f"  {case[0][:62]:62} {case[1]} | {o} -> {nw} -> {sl}")
