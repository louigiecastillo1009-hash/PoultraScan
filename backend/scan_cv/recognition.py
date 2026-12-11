"""Deterministic recognition verdict: combines the box detector, the on-device classifier and (only
when they disagree or are unsure) a vision-AI answer. Pure functions, no I/O, so every rule is tested.

Verdicts
    CONFIRMED   a chicken is present and counted (source says who decided)
    NO_CHICKEN  no chicken found
    UNCONFIRMED evidence is unclear and could not be settled; the user is asked for a clearer photo

Separate from everything else on purpose: recognition says "this is a chicken". Whether it can be
measured, weighed, assessed for health or called market-ready is decided by the later stages, so a
missing marker, hidden legs or an unusual breed never turns a real chicken into "no chicken".
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Evidence:
    strong_boxes: int                 # detector boxes at or above the production threshold
    weak_boxes: int                   # detector boxes between the weak floor and the threshold
    detector_top: float               # best box confidence (0 if none)
    gate_whole: float | None          # classifier score on the whole image (None = unavailable)
    gate_crop: float | None           # best classifier score on the top boxes (None = unavailable/none)

    @property
    def gate_best(self) -> float | None:
        values = [v for v in (self.gate_whole, self.gate_crop) if v is not None]
        return max(values) if values else None

    def to_public(self) -> dict:
        r = lambda v: None if v is None else round(v, 3)  # noqa: E731
        return {"strong_boxes": self.strong_boxes, "weak_boxes": self.weak_boxes,
                "detector_top": r(self.detector_top), "gate_whole": r(self.gate_whole), "gate_crop": r(self.gate_crop)}


@dataclass
class LocalVerdict:
    state: str                        # CONFIRMED | UNCERTAIN
    reason: str
    evidence: Evidence = field(repr=False, default=None)


def local_verdict(ev: Evidence, gate_accept: float) -> LocalVerdict:
    """What the on-device evidence says. UNCERTAIN means "ask the vision check", never "reject"."""
    gate = ev.gate_best
    if gate is None:
        # No classifier: keep the old rule (the detector alone decides); nothing to compare against.
        if ev.strong_boxes:
            return LocalVerdict("CONFIRMED", "detector_only", ev)
        return LocalVerdict("UNCERTAIN", "no_detection", ev)
    if ev.strong_boxes and gate >= gate_accept:
        return LocalVerdict("CONFIRMED", "detector_and_classifier_agree", ev)
    if ev.strong_boxes:
        return LocalVerdict("UNCERTAIN", "detector_only", ev)          # animal/person/object, or a crowd the classifier can't read
    if ev.weak_boxes or gate >= gate_accept:
        return LocalVerdict("UNCERTAIN", "weak_evidence", ev)
    return LocalVerdict("UNCERTAIN", "no_evidence", ev)


def settle(local: LocalVerdict, ai: dict | None, *, asked: bool) -> dict:
    """Final verdict. `ai` is the vision answer {present, count} or None when it was not asked or
    could not answer; `asked` says whether a request was attempted. Returns {verdict, source, reason,
    ai_needed, ...}.

    Availability rule: a vision-AI outage never makes recognition WORSE than the detector alone did
    before this check existed. Confident detector boxes stay accepted (flagged detector_unverified);
    only photos with no confident box are left unconfirmed.
    """
    if local.state == "CONFIRMED":
        return {"verdict": "CONFIRMED", "source": "local", "reason": local.reason, "ai_needed": False}

    if ai is not None:
        if ai.get("present"):
            return {"verdict": "CONFIRMED", "source": "ai", "reason": local.reason, "ai_needed": True,
                    "count": ai.get("count")}
        return {"verdict": "NO_CHICKEN", "source": "ai", "reason": local.reason, "ai_needed": True}

    if local.evidence is not None and local.evidence.strong_boxes:
        return {"verdict": "CONFIRMED", "source": "detector_unverified", "reason": local.reason,
                "ai_needed": True, "ai_unavailable": asked}
    if local.reason == "no_evidence":
        return {"verdict": "NO_CHICKEN", "source": "local", "reason": local.reason, "ai_needed": asked,
                "ai_unavailable": asked}
    return {"verdict": "UNCONFIRMED", "source": "local", "reason": local.reason, "ai_needed": asked,
            "ai_unavailable": asked}
