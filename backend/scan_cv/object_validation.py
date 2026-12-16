"""Chicken Object Validator: is each detected box really a chicken?

Why this exists. The box detector is single-class ("the most chicken-like thing"), so a circular equipment stand,
a feeder or a bucket can arrive as a confident "chicken" (measured: 21 boxes on 21 equipment photos). Before this
module the pipeline only asked "is there at least one chicken in the PHOTO?" - one real bird confirmed the photo and
every other confident box was kept. The stand then became "Chicken 1", got an Unclear health result and was saved.

Object identity is decided HERE, before weight / health / fat / oil, and it is independent of those:

    VERIFIED_CHICKEN   a real chicken (measurements and health may still be unavailable - that is a different question)
    NOT_CHICKEN        clearly something else: removed, never assessed, never saved as a chicken
    UNCERTAIN_OBJECT   could not be settled: never silently accepted, never silently dropped (blocks finalisation)

Stages (cheapest first; every stage is bounded):

  2  local screen      malformed boxes and duplicate boxes are removed; no AI, no model
  2b local classifier  the on-device hen/cock classifier can VERIFY a crop (>= object_local_accept). It can never
                       REJECT: it scores most real chickens near 0 (white broilers, flocks, chicks), so a low score
                       only means "ask the vision model".
  3  vision check      ONE batched request: the photo with numbered boxes. A strict schema is enforced and nothing
                       the model says becomes a box or a count by itself.
  3b second look       a bounded number of expanded-context crops for uncertain candidates and for rejections that
                       contradict a very confident detector box.
  4  missed chickens   the vision model may only SUGGEST that chickens are missing; the detector's own tiled recovery
                       finds the boxes, and every recovered box goes through this same validator.

Provider failure is NOT a rejection and NOT a verification: candidates that could not be checked stay UNCERTAIN_OBJECT.
Pure logic apart from the injected `ask` callable (so every rule is testable without a model or a network).
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Callable, Literal

import cv2
import numpy as np
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from . import gate
from .config import ScanParams
from .counting import overlap

VERIFIED_CHICKEN = "VERIFIED_CHICKEN"
NOT_CHICKEN = "NOT_CHICKEN"
UNCERTAIN_OBJECT = "UNCERTAIN_OBJECT"
STATES = (VERIFIED_CHICKEN, NOT_CHICKEN, UNCERTAIN_OBJECT)

MAX_PROMPT_IMAGE_SIDE = 1024           # long side of the annotated photo sent to the vision model

# Callable(image_jpeg, prompt, parse) -> whatever `parse` returned, or None when no provider could answer.
# `parse(text)` returns None for an unusable answer so the provider chain moves on to the next provider.
Ask = Callable[[bytes, str, Callable[[str], "VisionVerification | None"]], "VisionVerification | None"]


# ---------------------------------------------------------------------------------------------- schema
class CandidateVerdict(BaseModel):
    model_config = ConfigDict(extra="ignore")
    candidate_id: str = Field(min_length=1, max_length=40)
    classification: Literal["chicken", "not_chicken", "uncertain"]
    reason: str = Field(default="", max_length=240)
    depiction: bool = False     # a drawing / painting / print / toy / statue / screen image rather than a physical animal


class VisionVerification(BaseModel):
    """What the vision model may say. Untrusted until `parse_response` has checked it against the real candidates."""
    model_config = ConfigDict(extra="ignore")
    candidates: list[CandidateVerdict] = Field(max_length=64)
    potential_missed_chickens: bool = False
    requires_recovery: bool = False
    scene_is_depiction: bool = False    # the WHOLE photo is a drawing / painting / print / screen image rather than a photograph


@dataclass
class ParsedVerification:
    """The validated answer: exactly one verdict per expected id, nothing else."""
    verdicts: dict[str, CandidateVerdict]
    missed_suspected: bool
    issues: list[str] = field(default_factory=list)       # for diagnostics only (never shown to farmers)
    scene_depiction: bool = False                          # the model called the scene a depiction, or a box reason names a drawing/painting
    scene_flagged: bool = False                            # the model EXPLICITLY called the whole scene a depiction


# A picture of a chicken is not a chicken. Measured: Gemini verified painted / engraved / illustrated chickens as "chicken"
# while its own reason said "Illustration of a complete rooster", and once said "White pigeon, not a chicken" next to a
# "chicken" classification. An answer that contradicts itself is not trusted: it can only move AWAY from "verified".
_DEPICTION = re.compile(r"^\W*(?:\w+\W+){0,2}?(?:illustrat\w*|drawing|painting|engraving|sketch|cartoon|statue|figurine|"
                        r"sculpture|artwork|plush|toy)\b", re.I)          # the depiction must be the SUBJECT of the reason
# A box REASON that names a picture (not merely a model's depiction flag: a carved pumpkin is flagged but is not a picture of an animal).
_PICTURE_HINT = re.compile(r"\b(?:drawing|illustrat\w*|painting|painted|engraving|cartoon|poster|printed|sketch)\b", re.I)
_DENIES = re.compile(r"\b(?:not|isn'?t|no)\s+(?:a\s+|an\s+|the\s+)?(?:live\s+|real\s+|actual\s+)?chicken\b", re.I)


def _trusted(v: "CandidateVerdict", issues: list[str]) -> "CandidateVerdict":
    """Never let a self-contradicting or depiction answer verify a candidate (toward not_chicken / uncertain only)."""
    if v.classification != "chicken":
        return v
    if v.depiction or _DEPICTION.search(v.reason or ""):
        issues.append("depiction_rejected")
        return v.model_copy(update={"classification": "not_chicken",
                                    "reason": ("picture or model of a chicken, not a live one: " + (v.reason or ""))[:240]})
    if _DENIES.search(v.reason or ""):
        issues.append("contradictory_answer")
        return v.model_copy(update={"classification": "uncertain", "reason": "the answer contradicts itself"})
    return v


def parse_response(raw, expected_ids: list[str]) -> ParsedVerification | None:
    """Strictly validate a provider answer. None = unusable (the provider chain should try the next provider).

    * the answer must be a JSON object that matches the schema;
    * unexpected ids are ignored (a model cannot add candidates), missing ids become uncertain;
    * an id answered twice with different classifications is uncertain, never "whichever came last";
    * `requires_recovery` with `potential_missed_chickens` false is inconsistent: both count as "maybe missed".
    """
    if isinstance(raw, str):
        try:
            from ai.orchestrator import extract_json
            raw = extract_json(raw)
        except Exception:  # noqa: BLE001 - malformed JSON is simply an unusable answer
            return None
    if not isinstance(raw, dict):
        return None
    try:
        data = VisionVerification.model_validate(raw)
    except ValidationError:
        return None
    wanted = set(expected_ids)
    issues: list[str] = []
    seen: dict[str, CandidateVerdict] = {}
    hint = bool(data.scene_is_depiction)
    for v in data.candidates:
        if v.candidate_id not in wanted:
            issues.append("unexpected_id")
            continue
        hint = hint or bool(_PICTURE_HINT.search(v.reason or "")) or (v.depiction and v.classification == "chicken")
        v = _trusted(v, issues)
        if v.candidate_id in seen:
            issues.append("duplicate_id")
            if seen[v.candidate_id].classification != v.classification:
                seen[v.candidate_id] = CandidateVerdict(candidate_id=v.candidate_id, classification="uncertain",
                                                        reason="conflicting answers")
            continue
        seen[v.candidate_id] = v
    for cid in expected_ids:
        if cid not in seen:
            issues.append("missing_id")
            seen[cid] = CandidateVerdict(candidate_id=cid, classification="uncertain", reason="no answer")
    if data.potential_missed_chickens != data.requires_recovery:
        issues.append("inconsistent_missed_flags")
    return ParsedVerification(seen, bool(data.potential_missed_chickens or data.requires_recovery), issues, hint,
                              bool(data.scene_is_depiction))


# ---------------------------------------------------------------------------------------------- prompts
_EVIDENCE = ("a recognisable chicken head, beak, comb or wattle; a feathered body; wings; legs or feet; "
             "chicken-specific body shape. Not every feature has to be visible: chickens can be partly hidden, "
             "seen from above, or facing away, and a missing head or comb alone is NOT a reason to reject")

BATCH_PROMPT = """You check detections for a poultry farm app. The photo has numbered boxes. Red boxes are detections
you must judge; green boxes were already confirmed and are shown only for context. The box numbered N has candidate_id "detection-N".

For EVERY red box decide whether it contains an actual LIVE chicken (hen, rooster or chick) or part of one:
 - "chicken": visible evidence such as {evidence}.
 - "not_chicken": equipment, stands, feeders, drinkers, buckets, containers, rocks, bags, shoes, people, tools,
   machinery, shadows, reflections, posters or pictures of chickens, other animals, or any region with no chicken features.
 - "uncertain": the evidence is insufficient (heavily hidden, too small, too blurry). Do not guess.
Set "depiction": true when the box shows a drawing, painting, engraving, print, toy, statue or an image on a screen instead
of a physically present animal. A depiction is "not_chicken" even when it depicts a chicken. Otherwise "depiction": false.
Do not assume every box is correct and do not assume how many chickens there should be.
Set "scene_is_depiction": true only if the WHOLE image is a drawing, painting, print, poster, card or screen image
rather than a photograph of a real place; otherwise false.

Also say whether any clearly visible live chicken has NO box at all (neither red nor green). Only say true if you can
actually see one; never invent chickens.

Reply with JSON only, exactly this shape:
{{"candidates": [{{"candidate_id": "detection-1", "classification": "chicken|not_chicken|uncertain", "depiction": false, "reason": "<=12 words"}}],
 "potential_missed_chickens": false, "requires_recovery": false, "scene_is_depiction": false}}
Judge only these red boxes: {ids}."""

CROP_PROMPT = """You check one detection for a poultry farm app. The picture is a wider view around one box
(the box is outlined in red). Decide whether the outlined box contains an actual LIVE chicken (hen, rooster or chick)
or part of one. Visible evidence can be {evidence}.
Equipment, stands, feeders, drinkers, buckets, containers, rocks, bags, shoes, people, tools, machinery, shadows,
reflections, pictures of chickens and other animals are "not_chicken". If the evidence is insufficient answer "uncertain".
Set "depiction": true for a drawing, painting, engraving, print, toy, statue or screen image of an animal (a depiction is
"not_chicken" even when it shows a chicken), otherwise false.
Reply with JSON only: {{"candidates": [{{"candidate_id": "{cid}", "classification": "chicken|not_chicken|uncertain",
"depiction": false, "reason": "<=12 words"}}], "potential_missed_chickens": false, "requires_recovery": false}}"""


DEPICTION_PROMPT = """One detection from a poultry farm app. The picture is a wider view around one box (outlined in red).
Question: is the outlined animal PHYSICALLY PRESENT and alive in a real photograph, or is it part of a drawing, painting,
illustration, print, poster, card, toy, statue or screen image? Look at brush strokes, outlines, flat colours, printed edges
and paper or canvas texture. Answer "chicken" only for a real, physically present live chicken; "not_chicken" for any
depiction (set "depiction": true) or any other object; "uncertain" if you cannot tell.
Reply with JSON only: {{"candidates": [{{"candidate_id": "{cid}", "classification": "chicken|not_chicken|uncertain",
"depiction": false, "reason": "<=12 words"}}], "potential_missed_chickens": false, "requires_recovery": false}}"""


def depiction_prompt(cid: str) -> str:
    return DEPICTION_PROMPT.format(cid=cid)


def batch_prompt(ids: list[str]) -> str:
    return BATCH_PROMPT.format(evidence=_EVIDENCE, ids=", ".join(ids))


def crop_prompt(cid: str) -> str:
    return CROP_PROMPT.format(evidence=_EVIDENCE, cid=cid)


# ---------------------------------------------------------------------------------------------- images
def _jpeg(image: np.ndarray, quality: int = 85) -> bytes:
    ok, buf = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise ValueError("could not encode the verification image")
    return buf.tobytes()


def annotate(image: np.ndarray, judge: list[dict], context: list[dict]) -> bytes:
    """The photo with numbered boxes: red = to judge, green = already confirmed (context). Downscaled for cost."""
    h, w = image.shape[:2]
    scale = min(1.0, MAX_PROMPT_IMAGE_SIDE / max(h, w))
    canvas = cv2.resize(image, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA) if scale < 1 else image.copy()
    thickness = max(2, int(round(max(canvas.shape[:2]) / 400)))
    font_scale = max(0.6, max(canvas.shape[:2]) / 900)
    for boxes, colour in ((context, (60, 180, 75)), (judge, (40, 40, 230))):
        for b in boxes:
            p1 = (int(b["x1"] * scale), int(b["y1"] * scale))
            p2 = (int(b["x2"] * scale), int(b["y2"] * scale))
            cv2.rectangle(canvas, p1, p2, colour, thickness)
            label = b["candidate_id"].split("-")[-1]
            (tw, th), base = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            y0 = max(th + base, p1[1])
            cv2.rectangle(canvas, (p1[0], y0 - th - base), (p1[0] + tw + 6, y0 + 2), colour, -1)
            cv2.putText(canvas, label, (p1[0] + 3, y0 - 2), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), thickness)
    return _jpeg(canvas)


def context_crop(image: np.ndarray, box: dict, expand: float) -> bytes:
    """A wider view around ONE box with the box outlined: surrounding context helps tell a bird from equipment."""
    h, w = image.shape[:2]
    bw, bh = box["x2"] - box["x1"], box["y2"] - box["y1"]
    x1, y1 = int(max(0, box["x1"] - bw * expand)), int(max(0, box["y1"] - bh * expand))
    x2, y2 = int(min(w, box["x2"] + bw * expand)), int(min(h, box["y2"] + bh * expand))
    view = image[y1:y2, x1:x2].copy()
    scale = min(1.0, 768 / max(view.shape[:2]))
    if scale < 1:
        view = cv2.resize(view, (int(view.shape[1] * scale), int(view.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    cv2.rectangle(view, (int((box["x1"] - x1) * scale), int((box["y1"] - y1) * scale)),
                  (int((box["x2"] - x1) * scale), int((box["y2"] - y1) * scale)), (40, 40, 230), 2)
    return _jpeg(view)


# ---------------------------------------------------------------------------------------------- decisions
@dataclass
class CandidateDecision:
    candidate_id: str
    state: str                                  # VERIFIED_CHICKEN | NOT_CHICKEN | UNCERTAIN_OBJECT
    reason: str
    source: str                                 # local_classifier | local_rule | vision | vision_recheck | provider_unavailable | ...
    box: dict = field(repr=False, default_factory=dict)
    evidence: dict = field(default_factory=dict)
    recovery_eligible: bool = False             # worth another look with a different frame / view

    def to_public(self) -> dict:
        """Diagnostics (stored with the scan photo, never as a chicken record)."""
        round_ = lambda v: None if v is None else round(float(v), 3)  # noqa: E731
        return {"candidate_id": self.candidate_id, "state": self.state, "reason": self.reason[:160],
                "source": self.source, "recovery_eligible": self.recovery_eligible,
                "detector_confidence": round_(self.box.get("confidence")),
                "box": {k: round(float(self.box[k]), 1) for k in ("x1", "y1", "x2", "y2") if k in self.box},
                **{k: v for k, v in self.evidence.items() if v is not None}}


@dataclass
class Outcome:
    decisions: list[CandidateDecision] = field(default_factory=list)
    dropped: list[dict] = field(default_factory=list)          # duplicates / malformed boxes (not candidates)
    missed_suspected: bool = False
    vision_status: str = "not_needed"          # not_needed | ok | unavailable | skipped
    vision_calls: int = 0
    issues: list[str] = field(default_factory=list)

    def of(self, state: str) -> list[CandidateDecision]:
        return [d for d in self.decisions if d.state == state]

    @property
    def accepted(self) -> list[dict]:
        return [d.box for d in self.of(VERIFIED_CHICKEN)]

    @property
    def unresolved(self) -> list[CandidateDecision]:
        return self.of(UNCERTAIN_OBJECT)

    def summary(self) -> dict:
        return {"active": True, "verified": len(self.of(VERIFIED_CHICKEN)), "rejected": len(self.of(NOT_CHICKEN)),
                "unresolved": len(self.unresolved), "dropped": self.dropped, "missed_suspected": self.missed_suspected,
                "vision_status": self.vision_status, "vision_calls": self.vision_calls, "issues": self.issues,
                "candidates": [d.to_public() for d in self.decisions]}


# ---------------------------------------------------------------------------------------------- stage 2
def _valid_box(b: dict, width: int, height: int) -> bool:
    try:
        x1, y1, x2, y2 = (float(b[k]) for k in ("x1", "y1", "x2", "y2"))
    except (KeyError, TypeError, ValueError):
        return False
    if not all(math.isfinite(v) for v in (x1, y1, x2, y2)) or x2 - x1 < 4 or y2 - y1 < 4:
        return False
    return x2 > 0 and y2 > 0 and x1 < width and y1 < height


def local_screen(boxes: list[dict], width: int, height: int, params: ScanParams) -> tuple[list[dict], list[dict]]:
    """Remove malformed and duplicate boxes. Two chickens may overlap a lot, so only a near-identical box (IoU at or
    above object_duplicate_iou) counts as a duplicate; ordinary overlap is never merged here."""
    kept: list[dict] = []
    dropped: list[dict] = []
    for b in sorted(boxes, key=lambda x: -x.get("confidence", 0.0)):
        if not _valid_box(b, width, height):
            dropped.append({"candidate_id": b.get("candidate_id"), "reason": "invalid_box"})
        elif b.get("class_name") not in (None, "chicken"):
            dropped.append({"candidate_id": b.get("candidate_id"), "reason": "unsupported_class"})
        elif any(overlap(k, b)[0] >= params.object_duplicate_iou for k in kept):
            dropped.append({"candidate_id": b.get("candidate_id"), "reason": "duplicate_box"})
        else:
            kept.append(b)
    return kept, dropped


def _crop_score(image: np.ndarray, b: dict) -> float | None:
    try:
        if not gate.available():
            return None
        x1, y1, x2, y2 = (int(max(0, b[k])) for k in ("x1", "y1", "x2", "y2"))
        crop = image[y1:y2, x1:x2]
        return None if crop.size == 0 else gate.chicken_score(crop)
    except Exception:  # noqa: BLE001 - supporting evidence only
        return None


# ---------------------------------------------------------------------------------------------- the validator
def assign_ids(boxes: list[dict], start: int = 1) -> int:
    """Stable internal ids ("detection-N"), kept through recovery. Returns the next free number."""
    n = start
    for b in boxes:
        if not b.get("candidate_id"):
            b["candidate_id"] = f"detection-{n}"
        n += 1
    return n


def _decision_from(v: CandidateVerdict, box: dict, source: str, **evidence) -> CandidateDecision:
    state = {"chicken": VERIFIED_CHICKEN, "not_chicken": NOT_CHICKEN}.get(v.classification, UNCERTAIN_OBJECT)
    return CandidateDecision(v.candidate_id, state, v.reason or v.classification, source, box, evidence,
                             recovery_eligible=state == UNCERTAIN_OBJECT)


def _rechecks(image, decisions: list[CandidateDecision], params: ScanParams, ask: Ask, outcome: Outcome) -> None:
    """Bounded second look with wider context: uncertain candidates first, then rejections that contradict a very
    confident detector box. A rejection only stands if the second look agrees; otherwise it becomes uncertain."""
    contested = [d for d in decisions if d.state == NOT_CHICKEN and d.source == "vision"
                 and d.box.get("confidence", 0) >= params.object_reject_recheck_conf]
    queue = ([d for d in decisions if d.state == UNCERTAIN_OBJECT] + contested)[: params.object_recheck_max]
    for d in queue:
        ids = [d.candidate_id]
        answer = ask(context_crop(image, d.box, params.object_context_expand), crop_prompt(d.candidate_id),
                     lambda text, ids=ids: parse_response(text, ids))
        outcome.vision_calls += 1
        if answer is None:
            if d.state == NOT_CHICKEN:       # could not confirm a contested rejection: not safe to drop it
                d.state, d.reason, d.source, d.recovery_eligible = UNCERTAIN_OBJECT, "rejection not confirmed", "vision_recheck", True
            continue
        again = answer.verdicts[d.candidate_id]
        if d.state == NOT_CHICKEN:
            if again.classification != "not_chicken":
                d.state, d.reason, d.source, d.recovery_eligible = UNCERTAIN_OBJECT, "second look disagreed", "vision_recheck", True
            else:
                d.source = "vision_recheck"
            continue
        if again.classification != "uncertain":
            fresh = _decision_from(again, d.box, "vision_recheck", detector_confidence=d.box.get("confidence"))
            d.state, d.reason, d.source, d.recovery_eligible = fresh.state, fresh.reason, fresh.source, False


def _depiction_recheck(image, outcome: Outcome, params: ScanParams, ask: Ask, strict: bool = True) -> None:
    """The scene shows signs of being (or containing) a depiction. A verified candidate in such a scene is re-asked with a
    question about physical presence, INCLUDING candidates the on-device classifier accepted (it cannot tell a painted hen from a
    live one). It stays verified only if that second look says live; otherwise it moves toward not-chicken / uncertain."""
    for d in outcome.of(VERIFIED_CHICKEN)[: 2 * params.max_group_size]:
        ids = [d.candidate_id]
        answer = ask(context_crop(image, d.box, params.object_context_expand), depiction_prompt(d.candidate_id),
                     lambda text, ids=ids: parse_response(text, ids))
        outcome.vision_calls += 1
        again = answer.verdicts[d.candidate_id] if answer else None
        if again is not None and again.classification == "chicken":
            d.evidence["depiction_check"] = "live"
            continue
        if not strict and (again is None or again.classification == "uncertain"):
            continue          # only a box REASON hinted at a picture and the second look could not tell: keep the first verdict
        d.state = NOT_CHICKEN if again is not None and again.classification == "not_chicken" else UNCERTAIN_OBJECT
        d.reason, d.source, d.recovery_eligible = "picture or unconfirmed in a scene that looks like a picture", "depiction_recheck", False
        outcome.issues.append("depiction_scene_demoted")


def validate(image: np.ndarray, boxes: list[dict], params: ScanParams, ask: Ask | None, *,
             decided: list[CandidateDecision] | None = None) -> Outcome:
    """Validate candidate boxes (pixel x1/y1/x2/y2 + confidence). Never raises for provider problems."""
    h, w = image.shape[:2]
    outcome = Outcome()
    assign_ids(boxes, 1 + len(decided or []))
    kept, outcome.dropped = local_screen(boxes, w, h, params)
    pending: list[dict] = []
    for b in kept:
        score = _crop_score(image, b)
        if score is not None and score >= params.object_local_accept:
            outcome.decisions.append(CandidateDecision(
                b["candidate_id"], VERIFIED_CHICKEN, "on-device classifier recognises a chicken", "local_classifier", b,
                {"classifier": score}))
        else:
            b["_classifier"] = score
            pending.append(b)
    verified_here = len(outcome.of(VERIFIED_CHICKEN))
    if not pending:
        return outcome
    if verified_here > params.max_group_size:
        # Already over the batch limit with certainty: the scan is rejected as "too many", so spend nothing more.
        outcome.vision_status = "skipped"
        outcome.decisions += [CandidateDecision(b["candidate_id"], UNCERTAIN_OBJECT, "not checked: group already over the limit",
                                                "skipped", b, {"classifier": b.get("_classifier")}) for b in pending]
        return outcome
    batch, overflow = pending[: params.object_batch_max], pending[params.object_batch_max:]
    for b in overflow:
        outcome.decisions.append(CandidateDecision(b["candidate_id"], UNCERTAIN_OBJECT, "too many candidates to verify at once",
                                                   "skipped", b, {"classifier": b.get("_classifier")}, True))
    if ask is None:
        outcome.vision_status = "unavailable"
        outcome.decisions += [CandidateDecision(b["candidate_id"], UNCERTAIN_OBJECT, "no visual verifier available",
                                                "provider_unavailable", b, {"classifier": b.get("_classifier")}, True) for b in batch]
        return outcome

    ids = [b["candidate_id"] for b in batch]
    context = [d.box for d in outcome.of(VERIFIED_CHICKEN)] + [d.box for d in (decided or []) if d.state == VERIFIED_CHICKEN]
    answer = ask(annotate(image, batch, context), batch_prompt(ids), lambda text: parse_response(text, ids))
    outcome.vision_calls += 1
    if answer is None:
        outcome.vision_status = "unavailable"
        outcome.decisions += [CandidateDecision(b["candidate_id"], UNCERTAIN_OBJECT, "verification unavailable",
                                                "provider_unavailable", b, {"classifier": b.get("_classifier")}, True) for b in batch]
        return outcome
    outcome.vision_status = "ok"
    outcome.issues = list(answer.issues)
    outcome.missed_suspected = answer.missed_suspected
    fresh = [_decision_from(answer.verdicts[b["candidate_id"]], b, "vision", classifier=b.get("_classifier")) for b in batch]
    _rechecks(image, fresh, params, ask, outcome)
    outcome.decisions += fresh
    if answer.scene_depiction:
        _depiction_recheck(image, outcome, params, ask, strict=answer.scene_flagged)
    for b in pending:
        b.pop("_classifier", None)
    return outcome


def merge_outcomes(first: Outcome, second: Outcome) -> Outcome:
    """Combine a recovery round with the first round. The first round's `missed_suspected` is kept as a record."""
    first.decisions += second.decisions
    first.dropped += second.dropped
    first.vision_calls += second.vision_calls
    first.issues += second.issues
    if second.vision_status == "unavailable" or first.vision_status == "not_needed":
        first.vision_status = second.vision_status if second.vision_status != "not_needed" else first.vision_status
    return first


def new_boxes(merged: list[dict], known: list[dict], params: ScanParams) -> list[dict]:
    """Recovered boxes that are genuinely new: not the same bird as an already decided box (accepted OR rejected, so
    a rejected stand is not re-proposed by the tiles), and not mostly inside one."""
    fresh = []
    for m in merged:
        if m.get("candidate_id"):
            continue
        same = any((lambda iou, inside: iou >= 0.5 or inside >= params.containment_suppress)(*overlap(k, m)) for k in known)
        if not same:
            fresh.append(m)
    return fresh


def recover_missed(image: np.ndarray, outcome: Outcome, weak: list[dict], params: ScanParams, ask: Ask | None,
                   *, recover=None) -> tuple[Outcome, dict]:
    """The vision model suspects chickens without a box. Run the detector's own bounded tiled recovery, then validate
    only the genuinely new boxes. Nothing the vision model says is turned into a box here."""
    from . import recovery
    recover = recover or recovery.recover
    known = [d.box for d in outcome.decisions]
    merged, info = recover(image, outcome.accepted, weak, params, force_reasons=["vision_suspects_missed"])
    fresh = new_boxes(merged, known, params)
    info = dict(info, new_candidates=len(fresh), validated_new=0)
    if not fresh:
        return outcome, info
    second = validate(image, fresh, params, ask, decided=outcome.decisions)
    info["validated_new"] = len(second.of(VERIFIED_CHICKEN))
    return merge_outcomes(outcome, second), info


def verify_weak(image: np.ndarray, outcome: Outcome, weak: list[dict], params: ScanParams) -> tuple[Outcome, dict]:
    """Weak detector boxes that nothing explains: verify them as chickens with the on-device classifier ONLY.

    Candidates are best-first, capped at `weak_verify_max`, and skipped when they overlap (or sit inside) a box that already has
    a decision (accepted OR rejected, so a rejected stand is not re-proposed) or an earlier weak candidate (so one bird
    seen twice is not counted twice). Only a VERIFIED_CHICKEN decision is kept. A candidate the classifier cannot verify is
    reported in the audit and discarded: it is neither a chicken nor a non-chicken, and it must never block a scan."""
    known = [d.box for d in outcome.decisions]
    chosen: list[dict] = []
    for w in sorted(weak, key=lambda b: -b.get("confidence", 0.0)):
        if w.get("candidate_id"):
            continue
        if any((lambda iou, inside: iou >= 0.3 or inside >= params.containment_suppress)(*overlap(k, w)) for k in known + chosen):
            continue
        chosen.append(dict(w))
        if len(chosen) >= params.weak_verify_max:
            break
    info = {"considered": len(weak), "examined": len(chosen), "verified": 0, "not_verified": 0, "candidates": []}
    if not chosen:
        return outcome, info
    second = validate(image, chosen, params, None, decided=outcome.decisions)       # ask=None: local classifier only
    kept = []
    for d in second.decisions:
        row = {"candidate_id": d.candidate_id, "state": d.state, "detector_confidence": round(float(d.box.get("confidence", 0)), 3),
               "classifier": (d.evidence or {}).get("classifier") if isinstance(d.evidence, dict) else None}
        info["candidates"].append(row)
        if d.state == VERIFIED_CHICKEN:
            d.box["weak_verified"] = True      # identity settled by the classifier; the weak detector score is not held against it
            kept.append(d)
            info["verified"] += 1
        else:
            info["not_verified"] += 1
    second.decisions = kept
    second.issues, second.vision_calls = [], 0
    second.vision_status = "not_needed"
    return merge_outcomes(outcome, second), info


def to_public_state(decision: CandidateDecision | None) -> dict | None:
    if decision is None:
        return None
    return {"candidate_id": decision.candidate_id, "state": decision.state, "source": decision.source}


__all__ = ["VERIFIED_CHICKEN", "NOT_CHICKEN", "UNCERTAIN_OBJECT", "STATES", "ParsedVerification", "parse_response",
           "validate", "recover_missed", "verify_weak", "merge_outcomes", "Outcome", "CandidateDecision"]
