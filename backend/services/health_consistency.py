"""Local consistency check between a chicken's health verdict and the evidence it was built from.

WHY: the verdict (Healthy / Not Healthy / insufficient evidence) is produced by the local rule engine from structured observations,
and reviewers (Groq and others) can only dispute a sign. So a verdict that contradicts its own evidence should be impossible; this
module makes that an enforced invariant rather than an assumption, at no cost: it is plain Python, no provider and no extra request.

It checks structured fields only (symptom ids, region ratings, statuses). It never searches free text, so "no visible wound" can
never be mistaken for a wound. It does NOT check that the vision model's observations are true; it only checks that the verdict
follows from them. When they disagree it never invents a result: it falls back to the safest honest one.

  * Not Healthy needs at least one supported sign (an OBSERVED, vocabulary-backed sign the vision model actually supplied for THIS
    chicken), or a serious farmer report. Without one it becomes "insufficient evidence", not Healthy.
  * Healthy needs sufficient coverage, no unresolved sign and no observed sign. A visible sign beats a Healthy label.
  * A sign nobody supplied (not in the vocabulary, or not among this chicken's own observations) is never supporting evidence.
"""
from __future__ import annotations

from schemas.analysis_schema import STATUS_LABELS, ObservationStatus, ScreeningStatus
from services.health_engine import HEALTH_STATUS_BY_SCREENING, structured_result
from services.health_validator import evidence_sufficient
from services.knowledge_loader import KnowledgeBase, load_knowledge
from services.symptom_matcher import normalize_symptom
from utils.user_messages import health_summary

NOT_HEALTHY_STATUSES = {s.value for s, h in HEALTH_STATUS_BY_SCREENING.items() if h == "NOT_HEALTHY"}
UNRESOLVED = {ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE.value, ScreeningStatus.RESCAN_REQUIRED.value}


def supplied_symptom_ids(raw, kb: KnowledgeBase) -> set[str] | None:
    """Vocabulary ids among a chicken's OWN raw observations (dict or model); None when the raw answer is not available."""
    if raw is None:
        return None
    rows = raw.get("observations", []) if isinstance(raw, dict) else getattr(raw, "observations", [])
    out = set()
    for row in rows or []:
        term = row.get("symptom", "") if isinstance(row, dict) else getattr(row, "symptom", "")
        sid = normalize_symptom(term, kb)["symptom_id"]
        if sid:
            out.add(sid)
    return out


def _supporting_ids(screening: dict, kb: KnowledgeBase, supplied: set[str] | None) -> set[str]:
    ids = set()
    for o in screening.get("observations") or []:
        sid = o.get("symptom_id")
        if o.get("status") != ObservationStatus.OBSERVED.value or sid not in kb.symptoms:
            continue                                   # unknown / invented symptom: never supporting evidence
        if supplied is not None and sid not in supplied:
            continue                                   # not among this chicken's own observations: not supporting evidence
        ids.add(sid)
    return ids


def _restate(screening: dict, status: ScreeningStatus, reason: str, issues: list[str], supporting: set[str]) -> dict:
    """The same evidence, honestly re-labelled. Derived fields are rebuilt by the same helper the rule engine uses."""
    fixed = dict(screening)
    fixed["status"] = status.value
    fixed["status_label"] = STATUS_LABELS[status]
    fixed["summary"] = health_summary(status.value)
    fixed["reasons"] = [reason] + [r for r in screening.get("reasons", []) if r != reason][:2]
    fixed.update(structured_result(status, [o for o in screening.get("observations", []) if o.get("symptom_id") in supporting],
                                   set(screening.get("assessed_regions") or []),
                                   screening.get("uncertain_observations") or [], screening.get("set_aside_observations") or []))
    fixed["provenance"] = {**(screening.get("provenance") or fixed["provenance"])}
    fixed["consistency"] = {"consistent": False, "issues": issues, "resolved_as": HEALTH_STATUS_BY_SCREENING[status]}
    return fixed


def check(screening: dict, kb: KnowledgeBase | None = None, raw=None, reported_urgent: bool = False) -> dict:
    """Return the screening unchanged (annotated consistent) or restated to match its own evidence."""
    kb = kb or load_knowledge()
    if screening.get("provider_unavailable") or screening.get("status") not in HEALTH_STATUS_BY_SCREENING_VALUES:
        return screening
    status = ScreeningStatus(screening["status"])
    claimed = HEALTH_STATUS_BY_SCREENING[status]
    supporting = _supporting_ids(screening, kb, supplied_symptom_ids(raw, kb))
    farmer_urgent = reported_urgent or any(r.get("id") in kb.rules.urgent_reported_any for r in screening.get("farmer_reported") or [])
    issues: list[str] = []

    if claimed == "NOT_HEALTHY" and not supporting and not farmer_urgent:
        issues.append("Not Healthy had no supported visible sign behind it.")
        return _restate(screening, ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE,
                        "No supported visible sign was found for this chicken, so no conclusion was drawn.", issues, supporting)

    if claimed == "HEALTHY":
        if supporting:
            issues.append("Healthy was recorded although a visible sign was observed.")
            return _restate(screening, ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES,
                            "A visible sign was observed, so this chicken cannot be called healthy.", issues, supporting)
        blocking = [u for u in screening.get("uncertain_observations") or [] if u.get("blocking", True)]
        partial = set(screening.get("partly_visible_regions") or [])
        if blocking or not evidence_sufficient(kb.rules, set(screening.get("assessed_regions") or []), partial):
            issues.append("Healthy was recorded without enough clear evidence.")
            return _restate(screening, ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE,
                            "There was not enough clear evidence to call this chicken healthy.", issues, supporting)

    return {**screening, "consistency": {"consistent": True, "issues": [], "resolved_as": claimed}}


HEALTH_STATUS_BY_SCREENING_VALUES = {s.value for s in HEALTH_STATUS_BY_SCREENING}
