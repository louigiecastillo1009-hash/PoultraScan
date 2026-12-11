"""Rule-based verification layer. Independent of Gemini: the model can describe
what it sees, but only these rules decide the screening status."""
from __future__ import annotations

from utils.user_messages import HEALTH_REASONS

from schemas.analysis_schema import ScreeningStatus
from services.knowledge_loader import KnowledgeBase


def determine_status(*, kb: KnowledgeBase, usable: bool, chicken_visible: bool,
                     observed: set[str], uncertain: list[dict], assessed_regions: set[str],
                     associations: list[dict], reported: set[str]) -> tuple[ScreeningStatus, list[str]]:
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

    if len(assessed_regions) < rules.min_regions_assessed_for_no_abnormality:
        reasons.append(
            f"Only {len(assessed_regions)} body part(s) could be seen clearly. "
            f"At least {rules.min_regions_assessed_for_no_abnormality} are needed to say no issues were seen."
        )
        return ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE, reasons

    # The per-part detail ("Body parts checked") stays available in region_findings / assessed_regions.
    reasons.append(HEALTH_REASONS["all_clear"])
    return ScreeningStatus.NO_VISIBLE_ABNORMALITIES, reasons
