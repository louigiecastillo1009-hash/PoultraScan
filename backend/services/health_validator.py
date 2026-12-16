"""Rule-based verification layer. Independent of Gemini: the model can describe
what it sees, but only these rules decide the screening status."""
from __future__ import annotations

from utils.user_messages import HEALTH_REASONS

from schemas.analysis_schema import ScreeningStatus
from services.knowledge_loader import KnowledgeBase


def evidence_sufficient(rules, visible: set[str], partial: set[str]) -> bool:
    """Enough of the bird was seen to say "no visible abnormalities" for the parts that WERE seen.

    Not every body part has to be visible (overhead, from behind, head turned and legs hidden are all normal photos), but a hidden
    part is never treated as normal and a bird of which almost nothing was seen is never called healthy. Two ways to qualify:
      * the original rule: enough regions clearly visible; or
      * partial coverage: clearly visible + partly visible regions are enough, at least a few are clearly visible, and they span
        more than one part of the bird (head / body / limbs), so one corner of one region can never carry the result.
    """
    if len(visible) >= rules.min_regions_assessed_for_no_abnormality:
        return True
    if not rules.allow_partial_coverage:
        return False
    seen = visible | partial
    if len(seen) < rules.min_regions_including_partial or len(visible) < rules.min_clearly_visible_with_partial:
        return False
    groups = sum(1 for members in rules.region_groups.values() if seen & set(members))
    return groups >= rules.min_region_groups


def determine_status(*, kb: KnowledgeBase, usable: bool, chicken_visible: bool,
                     observed: set[str], uncertain: list[dict], assessed_regions: set[str],
                     associations: list[dict], reported: set[str],
                     partial_regions: set[str] | None = None) -> tuple[ScreeningStatus, list[str]]:
    """Return (status, reasons). Order encodes precedence; every branch names its reason."""
    rules = kb.rules
    reasons: list[str] = []

    if not chicken_visible:
        return ScreeningStatus.RESCAN_REQUIRED, [HEALTH_REASONS["no_chicken"]]
    if not usable:
        return ScreeningStatus.RESCAN_REQUIRED, [HEALTH_REASONS["poor_image"]]

    urgent_visible = sorted(observed & set(rules.urgent_visible_any))
    for combo in rules.urgent_visible_combinations:
        if set(combo) <= observed:
            urgent_visible.extend(s for s in combo if s not in urgent_visible)
    urgent_reported = sorted(reported & set(rules.urgent_reported_any))
    if urgent_visible or urgent_reported:
        if urgent_visible:
            reasons.append("Seen in the photo: " + ", ".join(kb.symptoms[s].label for s in urgent_visible)
                           + ". These signs can be linked to serious disease that must be reported.")
        if urgent_reported:
            reasons.append("You reported: " + ", ".join(kb.reportable[s].label for s in urgent_reported) + ".")
        return ScreeningStatus.URGENT_VET_ASSESSMENT, reasons

    if associations:
        names = ", ".join(a["name"] for a in associations[:3])
        reasons.append(f"The signs seen are linked in the references to: {names}. This is not a diagnosis.")
        return ScreeningStatus.FURTHER_EXAMINATION_RECOMMENDED, reasons

    if observed:
        signs = ", ".join(kb.symptoms[s].label.lower() for s in sorted(observed))
        reasons.append(f"A visible sign was seen: {signs}. On its own it does not point to a specific problem.")
        return ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES, reasons

    blocking = [u for u in uncertain if u.get("blocking", True)]
    if blocking:
        reasons.append(HEALTH_REASONS["unclear"])
        return ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE, reasons

    if not evidence_sufficient(rules, assessed_regions, partial_regions or set()):
        reasons.append(
            f"Only {len(assessed_regions)} body part(s) could be seen clearly"
            + (f" and {len(partial_regions)} partly" if partial_regions else "")
            + ". Not enough of the chicken was visible to say no issues were seen."
        )
        return ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE, reasons

    # The per-part detail ("Body parts checked") stays available in region_findings / assessed_regions.
    reasons.append(HEALTH_REASONS["all_clear"])
    return ScreeningStatus.NO_VISIBLE_ABNORMALITIES, reasons
