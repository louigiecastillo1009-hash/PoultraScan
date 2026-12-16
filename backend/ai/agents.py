"""Health review agents (reasoning, verification, arbitration, visual re-check).

Authority rules enforced here, in code, not in prompts:
  * Reviewers receive compact structured evidence, never the whole KB or history.
  * Reviewer output is untrusted: it is schema-validated, restricted to the
    symptoms we sent, and truncated.
  * A reviewer can only DISPUTE an observation. A dispute never deletes or
    "heals" anything: it downgrades the observation to UNCERTAIN and the local
    rule engine recomputes the status (so the usual result is "insufficient
    evidence"/"further examination", never "healthy by AI say-so").
  * Agreement never upgrades or confirms anything; text agreement is not visual
    confirmation, and a verifier never reuses the reasoner's model.
  * Serious (urgent) signs are not downgraded by text-only reviewers.
"""
from __future__ import annotations

import copy
import json
import logging
from dataclasses import dataclass, field
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field

from ai.orchestrator import Orchestrator, ScanBudget, get_orchestrator
from ai.parallel import map_bounded
from services import health_consistency
from services.health_engine import screen_chicken
from services.knowledge_loader import KnowledgeBase, load_knowledge
from services.symptom_matcher import normalize_symptom
from utils.market_readiness import MARKET_TARGET_KG

logger = logging.getLogger("ai.agents")

REVIEW_STATUSES = {"POSSIBLE_VISIBLE_ABNORMALITIES", "FURTHER_EXAMINATION_RECOMMENDED", "URGENT_VET_ASSESSMENT"}
MOBILITY_SYMPTOMS = {"LEG_PARALYSIS_OR_SPLAYED", "FOOTPAD_SWELLING_OR_LAMENESS", "LEG_BOWING_OR_DEFORMITY",
                     "WALKING_ON_HOCKS", "PROSTRATE_UNABLE_TO_STAND"}
EVIDENCE_MESSAGES = {
    "closer_image": "Take a closer, sharper photo of the affected area.",
    "other_angle": "Take another photo of the chicken from a different position.",
    "mobility_video": "Record a short video of the bird standing and walking; a single photo cannot show movement problems.",
    "better_lighting": "Retake the photo in even daylight without strong shadows.",
}


class Verdict(str, Enum):
    SUPPORTED = "SUPPORTED"                   # consistent with the evidence text (NOT a confirmation)
    POSSIBLY_NORMAL = "POSSIBLY_NORMAL"       # a normal explanation is plausible
    UNSUPPORTED = "UNSUPPORTED"               # evidence does not support the claim
    NEEDS_MORE_EVIDENCE = "NEEDS_MORE_EVIDENCE"


DISPUTES = {Verdict.POSSIBLY_NORMAL, Verdict.UNSUPPORTED}


class ObsVerdict(BaseModel):
    model_config = ConfigDict(extra="ignore")
    symptom: str = Field(max_length=80)
    verdict: Verdict
    note: str = Field("", max_length=400)
    request_visual: bool = False


class ChickenReview(BaseModel):
    model_config = ConfigDict(extra="ignore")
    chicken: int
    observations: list[ObsVerdict] = Field(default_factory=list, max_length=14)
    normal_explanations: list[str] = Field(default_factory=list, max_length=6)
    missing_evidence: list[str] = Field(default_factory=list, max_length=6)
    additional_evidence: list[str] = Field(default_factory=list, max_length=6)


@dataclass
class ReviewItem:
    index: int                      # position within the scan (the chicken's identity here)
    raw: dict | None                # validated observation (dict) the screening was built from
    screening: dict
    crop: bytes | None = None
    weight_kg: float | None = None
    reported: list[str] = field(default_factory=list)


# ---------------------------------------------------------------- context --

def _symptoms_for_review(screening: dict) -> list[dict]:
    """Observed and uncertain, identified, vocabulary-backed signs only."""
    seen, out = set(), []
    for o in screening.get("observations", []) + screening.get("uncertain_observations", []):
        sid = o.get("symptom_id")
        if sid and sid not in seen and o.get("status") in ("OBSERVED", "UNCERTAIN"):
            seen.add(sid)
            out.append(o)
    return out


def _context(item: ReviewItem, kb: KnowledgeBase) -> dict:
    """Compact evidence for ONE chicken: no images, no history, no full KB."""
    s = item.screening
    return {
        "chicken": item.index,
        "regions_not_clearly_visible": s.get("not_assessed_regions", []),
        "image_quality_issues": (s.get("image_quality") or {}).get("issues", []),
        "signs": [{
            "symptom": o["symptom_id"], "region": o.get("region"), "status": o.get("status"),
            "specificity": kb.symptoms[o["symptom_id"]].specificity,
            "what_it_is": kb.symptoms[o["symptom_id"]].description[:140],
            "photo_evidence": (o.get("evidence") or "")[:160],
            # The observer's own qualifiers, only when it gave them (see schemas.analysis_schema.Observation).
            **({"observer_says_clearly_visible": o["clearly_visible"]} if o.get("clearly_visible") is not None else {}),
            **({"observer_names_ordinary_cause": o["normal_cause"].replace("_", " ")} if o.get("normal_cause") else {}),
        } for o in _symptoms_for_review(item.screening)],
        "candidate_conditions": [{
            "id": c["condition_id"], "name": c["name"],
            "matched": [m["id"] if isinstance(m, dict) and "id" in m else m for m in c.get("matched_symptoms", [])],
        } for c in s.get("possible_conditions", [])],
        "conflicts_found_by_rules": s.get("contradictions", []),
        "farmer_reported": [r["label"] for r in s.get("farmer_reported", [])],
        "breed_age": "not provided",
    }


_NORMAL_HINTS = None


def _normal_hints() -> list[str]:
    """Unverified (pending_review) normal-variation notes: hints for reviewers only."""
    global _NORMAL_HINTS
    if _NORMAL_HINTS is None:
        try:
            from pathlib import Path
            path = Path(__file__).resolve().parent.parent / "knowledge_base" / "healthy_indicators.json"
            _NORMAL_HINTS = [i["text"] for i in json.loads(path.read_text(encoding="utf-8"))["indicators"]]
        except (OSError, ValueError, KeyError):
            _NORMAL_HINTS = []
    return _NORMAL_HINTS


_RULES = (
    "Rules: use ONLY the symptom ids provided; never add new findings, diseases, probabilities, "
    "percentages, weights, treatments or diagnoses. A photo alone cannot confirm disease. "
    "You only see the text evidence the observer wrote, never the photo: never invent or assume what the photo shows. "
    "Use NEEDS_MORE_EVIDENCE only when the evidence text cannot decide; a hidden or unlisted body part is missing "
    "information, not a reason to reject a sign that was clearly described. "
    "Judge ONLY the sign and the evidence text given: whether the chicken is light, small, not market ready or has little fat "
    "is not health evidence and is never a reason. Choose SUPPORTED when the text clearly describes a visible injury, bleeding, "
    "swelling, discharge or deformity; POSSIBLY_NORMAL when the described appearance fits ordinary variation (uneven or ruffled "
    "feathers, moulting, natural bare skin, dirt, shadow, reflection, breed or age, resting) at least as well as a problem; "
    "UNSUPPORTED when the text does not describe the sign at all. Reply with JSON only."
)
_SHAPE = ('{"items":[{"chicken":<int>,"observations":[{"symptom":"<id>","verdict":'
          '"SUPPORTED|POSSIBLY_NORMAL|UNSUPPORTED|NEEDS_MORE_EVIDENCE","note":"<=25 words",'
          '"request_visual":false}],"normal_explanations":["<=20 words"],"missing_evidence":["<=20 words"],'
          '"additional_evidence":["closer_image|other_angle|mobility_video|better_lighting"]}]}')


def reasoning_prompt(contexts: list[dict]) -> tuple[str, str]:
    system = ("You review structured visual observations from a poultry scan for a screening tool. "
              "Judge whether each sign is adequately supported or may be a normal variation "
              "(breed, age, lighting, posture, camera angle). Do not assume the observer was right. "
              + _RULES)
    user = json.dumps({"unverified_normal_variation_hints": _normal_hints(), "chickens": contexts,
                       "reply_shape": _SHAPE}, separators=(",", ":"))
    return system, user


def verification_prompt(contexts: list[dict], prior: dict[int, ChickenReview], text_only: bool) -> tuple[str, str]:
    system = ("You are an independent auditor of a poultry screening result. Another reviewer's "
              "conclusions are included ONLY so you can find unsupported claims; do not defer to "
              "them. Check for contradictions, normal explanations and missing evidence. "
              + ("You see text only, so you cannot visually confirm anything. " if text_only else "")
              + _RULES)
    prior_compact = {str(i): [{"symptom": o.symptom, "verdict": o.verdict.value} for o in r.observations]
                     for i, r in prior.items()}
    user = json.dumps({"unverified_normal_variation_hints": _normal_hints(), "chickens": contexts,
                       "previous_reviewer": prior_compact, "reply_shape": _SHAPE}, separators=(",", ":"))
    return system, user


def visual_prompt(item: ReviewItem, kb: KnowledgeBase, symptoms: list[str]) -> tuple[str, str]:
    system = ("You inspect ONE cropped poultry photo. For each listed sign say whether it is clearly "
              "visible. Do not name diseases or give numbers. Reply with JSON only.")
    listing = [{"symptom": s, "what_it_is": kb.symptoms[s].description[:140]} for s in symptoms]
    user = json.dumps({"signs": listing, "reply_shape":
                       '{"signs":[{"symptom":"<id>","status":"OBSERVED|NOT_OBSERVED|UNCERTAIN"}]}'},
                      separators=(",", ":"))
    return system, user


# ------------------------------------------------------------ validation --

def make_review_parser(allowed: dict[int, set[str]]):
    """Validator for review output: restricted to chickens/signs we asked about."""
    def parse(data) -> dict[int, ChickenReview]:
        items = data.get("items") if isinstance(data, dict) else data
        if not isinstance(items, list):
            raise ValueError("items missing")
        out: dict[int, ChickenReview] = {}
        for raw in items:
            try:
                review = ChickenReview.model_validate(raw)
            except Exception:  # one bad item must not discard the others
                continue
            if review.chicken not in allowed:
                continue
            review.observations = [o for o in review.observations if o.symptom in allowed[review.chicken]]
            review.additional_evidence = [e for e in review.additional_evidence if e in EVIDENCE_MESSAGES]
            review.normal_explanations = [t[:160] for t in review.normal_explanations]
            review.missing_evidence = [t[:160] for t in review.missing_evidence]
            out[review.chicken] = review
        if not out:
            raise ValueError("no usable review items")
        return out
    return parse


def make_visual_parser(allowed: set[str]):
    def parse(data) -> dict[str, str]:
        rows = data.get("signs") if isinstance(data, dict) else data
        if not isinstance(rows, list):
            raise ValueError("signs missing")
        out = {r["symptom"]: r["status"] for r in rows
               if isinstance(r, dict) and r.get("symptom") in allowed
               and r.get("status") in ("OBSERVED", "NOT_OBSERVED", "UNCERTAIN")}
        if not out:
            raise ValueError("no usable signs")
        return out
    return parse


# ------------------------------------------------------------ reconcile --

def reconcile(item: ReviewItem, reviews: list[tuple[str, ChickenReview]], recheck: dict[str, str] | None,
              kb: KnowledgeBase) -> tuple[dict, list[dict]]:
    """Apply reviewer disputes through the rule engine. Returns (screening, adjustments)."""
    recheck = recheck or {}
    observed = {o["symptom_id"]: o for o in item.screening.get("observations", [])
                if o.get("symptom_id") and o.get("status") == "OBSERVED"}
    downgrade, adjustments = set(), []
    for sid, entry in observed.items():
        spec = kb.symptoms[sid].specificity
        urgent = sid in kb.rules.urgent_visible_any
        disputers = [name for name, r in reviews
                     if any(o.symptom == sid and o.verdict in DISPUTES for o in r.observations)]
        independent_no = recheck.get(sid) in ("NOT_OBSERVED", "UNCERTAIN")
        needed = 1 if spec == "nonspecific" else 2
        label = kb.symptoms[sid].label
        if independent_no:
            downgrade.add(sid)
            adjustments.append({"symptom": label, "action": "downgraded_to_uncertain",
                                "reason": "An independent visual re-check did not clearly see this sign."})
        elif disputers and not urgent and len(disputers) >= needed:
            downgrade.add(sid)
            adjustments.append({"symptom": label, "action": "downgraded_to_uncertain",
                                "reason": f"{len(disputers)} independent reviewer(s) found it unsupported or "
                                          "possibly normal; it is no longer treated as a finding."})
        elif disputers:
            adjustments.append({"symptom": label, "action": "kept_disputed",
                                "reason": "A reviewer questioned this sign but it is serious or only one "
                                          "reviewer disagreed, so it was kept for human review."
                                          if urgent else
                                          "Only one reviewer questioned this sign; it was kept."})
    if not downgrade or item.raw is None:
        return item.screening, adjustments
    modified = copy.deepcopy(item.raw)
    for o in modified.get("observations", []):
        if normalize_symptom(o.get("symptom", ""), kb)["symptom_id"] in downgrade and o.get("status") == "OBSERVED":
            o["status"] = "UNCERTAIN"
    return screen_chicken(modified, item.reported, kb), adjustments


def additional_evidence(screening: dict, reviews: list[tuple[str, ChickenReview]],
                        want_visual: bool) -> list[str]:
    kinds = []
    ids = {o.get("symptom_id") for o in _symptoms_for_review(screening)}
    if ids & MOBILITY_SYMPTOMS:
        kinds.append("mobility_video")   # deterministic: movement cannot be judged from one photo
    for _, r in reviews:
        kinds.extend(r.additional_evidence)
    if want_visual:
        kinds.append("closer_image")
    return [EVIDENCE_MESSAGES[k] for k in dict.fromkeys(kinds)]


# ------------------------------------------------------------- pipeline --

def _needs_reasoning(s: dict) -> bool:
    if s["status"] == "RESCAN_REQUIRED" or s.get("provider_unavailable"):
        return False
    return bool(s["status"] in REVIEW_STATUSES or s.get("uncertain_observations") or s.get("contradictions"))


def _chunks(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def review_screenings(items: list[ReviewItem], *, scan_id=None, orchestrator: Orchestrator | None = None,
                      kb: KnowledgeBase | None = None) -> tuple[list[dict], dict]:
    """Returns (final screening per item, usage summary). Never raises for provider problems."""
    kb = kb or load_knowledge()
    orch = orchestrator or get_orchestrator()
    budget = ScanBudget(orch.settings, scan_id)
    finals = {it.index: it.screening for it in items}
    by_index = {it.index: it for it in items}
    trace: dict[int, dict] = {it.index: {"stages": [], "adjustments": [], "independent_visual_confirmation": False}
                              for it in items}

    def stage(idx, name, outcome, provider=None, model=None):
        trace[idx]["stages"].append({"stage": name, "outcome": outcome, "provider": provider, "model": model})

    if orch.settings.agents_enabled:
        reasoning: dict[int, ChickenReview] = {}
        reasoner = set()
        todo = [it for it in items if _needs_reasoning(it.screening) and _symptoms_for_review(it.screening)]
        failed_reasoning = set()
        def reason(chunk):
            allowed = {it.index: {o["symptom_id"] for o in _symptoms_for_review(it.screening)} for it in chunk}
            system, user = reasoning_prompt([_context(it, kb) for it in chunk])
            return orch.run_json("health_reasoning", system=system, user=user, budget=budget,
                                 validate=make_review_parser(allowed))

        reasoning_chunks = list(_chunks(todo, orch.settings.chunk_size))   # independent -> concurrent
        for chunk, res in zip(reasoning_chunks, map_bounded(reason, reasoning_chunks, orch.settings.max_parallel)):
            for it in chunk:
                if res.ok and it.index in res.value:
                    reasoning[it.index] = res.value[it.index]
                    reasoner.add((res.provider, res.model))
                    stage(it.index, "health_reasoning", "completed", res.provider, res.model)
                else:
                    failed_reasoning.add(it.index)
                    stage(it.index, "health_reasoning", "unavailable")

        def disputed(idx):
            r = reasoning.get(idx)
            return bool(r and any(o.verdict in DISPUTES or o.verdict == Verdict.NEEDS_MORE_EVIDENCE
                                  for o in r.observations))

        verify = [it for it in todo if it.index in failed_reasoning or disputed(it.index) or
                  (it.screening["status"] in ("FURTHER_EXAMINATION_RECOMMENDED", "URGENT_VET_ASSESSMENT")
                   and it.weight_kg is not None and it.weight_kg >= MARKET_TARGET_KG)]
        verification: dict[int, ChickenReview] = {}
        verifier = set()
        avoid_reasoner = frozenset(reasoner)

        def verify_chunk(chunk):
            allowed = {it.index: {o["symptom_id"] for o in _symptoms_for_review(it.screening)} for it in chunk}
            text_only = not orch.can_run("evidence_verification", vision=True)
            system, user = verification_prompt([_context(it, kb) for it in chunk],
                                               {i: reasoning[i] for i in allowed if i in reasoning}, text_only)
            return orch.run_json("evidence_verification", system=system, user=user, budget=budget,
                                 validate=make_review_parser(allowed), avoid=avoid_reasoner)

        verify_chunks = list(_chunks(verify, orch.settings.chunk_size))
        for chunk, res in zip(verify_chunks, map_bounded(verify_chunk, verify_chunks, orch.settings.max_parallel)):
            for it in chunk:
                if res.ok and it.index in res.value:
                    verification[it.index] = res.value[it.index]
                    verifier.add((res.provider, res.model))
                    stage(it.index, "evidence_verification", "completed", res.provider, res.model)
                else:
                    stage(it.index, "evidence_verification",
                          "no_independent_model" if res.reason == "no_provider_available" else "unavailable")

        # Reviewers that disagree with each other: one bounded third opinion (never a tie-break by fiat).
        def conflict(idx):
            a, b = reasoning.get(idx), verification.get(idx)
            if not a or not b:
                return False
            va = {o.symptom: o.verdict in DISPUTES for o in a.observations}
            vb = {o.symptom: o.verdict in DISPUTES for o in b.observations}
            return any(va[s] != vb[s] for s in va.keys() & vb.keys())

        third: dict[int, ChickenReview] = {}
        arbitrate = [by_index[i] for i in verification if conflict(i)]
        for chunk in _chunks(arbitrate, orch.settings.chunk_size):
            allowed = {it.index: {o["symptom_id"] for o in _symptoms_for_review(it.screening)} for it in chunk}
            system, user = verification_prompt([_context(it, kb) for it in chunk],
                                               {i: verification[i] for i in allowed}, True)
            res = orch.run_json("advanced_analysis", system=system, user=user, budget=budget,
                                validate=make_review_parser(allowed), avoid=frozenset(reasoner | verifier))
            for it in chunk:
                if res.ok and it.index in res.value:
                    third[it.index] = res.value[it.index]
                    stage(it.index, "advanced_analysis", "completed", res.provider, res.model)

        # Selective independent visual re-check of unresolved, visible, usable regions.
        rechecks: dict[int, dict[str, str]] = {}
        visual_done = 0
        for it in verify:
            wants = verification.get(it.index)
            symptoms = sorted({o.symptom for o in wants.observations
                               if o.request_visual or o.verdict == Verdict.NEEDS_MORE_EVIDENCE}) if wants else []
            usable = (it.screening.get("image_quality") or {}).get("usable", True)
            if not symptoms or it.crop is None or not usable or visual_done >= orch.settings.max_visual_rechecks:
                continue
            if not orch.can_run("visual_verification", vision=True):
                continue
            system, user = visual_prompt(it, kb, symptoms)
            res = orch.run_json("visual_verification", system=system, user=user, budget=budget,
                                images=[it.crop], validate=make_visual_parser(set(symptoms)))
            visual_done += 1
            if res.ok:
                rechecks[it.index] = res.value
                stage(it.index, "visual_verification", "completed", res.provider, res.model)
            else:
                stage(it.index, "visual_verification", "unavailable")

        for it in items:
            revs = [(n, r) for n, r in (("reasoner", reasoning.get(it.index)),
                                        ("verifier", verification.get(it.index)),
                                        ("arbiter", third.get(it.index))) if r is not None]
            if not revs and it.index not in rechecks:
                continue
            final, adjustments = reconcile(it, revs, rechecks.get(it.index), kb)
            visual_ok = it.index in rechecks
            evidence = additional_evidence(
                final, revs, want_visual=bool(verification.get(it.index) and not visual_ok and any(
                    o.request_visual for o in verification[it.index].observations)))
            if evidence:
                final = {**final, "additional_evidence_requests": evidence}
            kept = {o["symptom_id"] for o in final.get("observations", []) if o.get("status") == "OBSERVED"}
            trace[it.index]["adjustments"] = adjustments
            trace[it.index]["independent_visual_confirmation"] = bool(
                visual_ok and any(v == "OBSERVED" and s in kept for s, v in rechecks[it.index].items()))
            trace[it.index]["unverified_normal_explanations"] = list(dict.fromkeys(
                t for _, r in revs for t in r.normal_explanations))[:4]
            trace[it.index]["initial_status"] = it.screening["status"]
            finals[it.index] = final

    out = []
    for it in items:
        t = trace[it.index]
        final = finals[it.index]
        if it.screening.get("health_recovery") and not final.get("health_recovery"):
            final = {**final, "health_recovery": it.screening["health_recovery"]}     # a re-screen must not lose the trace
        # The verdict must follow from this chicken's OWN evidence. Local, deterministic, no request (see health_consistency).
        final = health_consistency.check(final, kb, raw=it.raw)
        done = [{"stage": s["stage"], "provider": s["provider"]} for s in t["stages"] if s["outcome"] == "completed"]
        final = {**final, "provenance": {**(final.get("provenance") or {}), "review": done,
                                         "recovery": bool((final.get("health_recovery") or {}).get("resolved"))}}
        t["final_status"] = final["status"]
        t["review_unavailable"] = any(s["outcome"] != "completed" for s in t["stages"])
        if final.get("consistency") and not final["consistency"]["consistent"]:
            t["consistency_issues"] = final["consistency"]["issues"]
        out.append({**final, "review": t})
    return out, budget.summary()
