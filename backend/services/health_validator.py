"""Rule-based verification layer. Independent of Gemini: the model can describe
what it sees, but only these rules decide the screening status."""
from __future__ import annotations

from schemas.analysis_schema import ScreeningStatus
from services.knowledge_loader import KnowledgeBase


def determine_status(*, kb: KnowledgeBase, usable: bool, chicken_visible: bool,
                     observed: set[str], uncertain: list[dict], assessed_regions: set[str],
                     associations: list[dict], reported: set[str]) -> tuple[ScreeningStatus, list[str]]:
    """Return (status, reasons). Order encodes precedence; every branch names its reason."""
    rules = kb.rules
    reasons: list[str] = []

    if not chicken_visible:
        return ScreeningStatus.RESCAN_REQUIRED, ["No chicken was clearly visible in this image."]
    if not usable:
        return ScreeningStatus.RESCAN_REQUIRED, ["Image quality was too poor to assess the chicken."]

    urgent_visible = sorted(observed & set(rules.urgent_visible_any))
    for combo in rules.urgent_visible_combinations:
        if set(combo) <= observed:
            urgent_visible.extend(s for s in combo if s not in urgent_visible)
    urgent_reported = sorted(reported & set(rules.urgent_reported_any))
    if urgent_visible or urgent_reported:
        if urgent_visible:
            reasons.append("Observed: " + ", ".join(kb.symptoms[s].label for s in urgent_visible)
                           + " (signs the cited sources associate with reportable or high-mortality disease).")
        if urgent_reported:
            reasons.append("Reported: " + ", ".join(kb.reportable[s].label for s in urgent_reported) + ".")
        return ScreeningStatus.URGENT_VET_ASSESSMENT, reasons

    if associations:
        names = ", ".join(a["name"] for a in associations[:3])
        reasons.append(f"Observed signs are listed in the references for: {names}. This is not a diagnosis.")
        return ScreeningStatus.FURTHER_EXAMINATION_RECOMMENDED, reasons

    if observed:
        signs = ", ".join(kb.symptoms[s].label.lower() for s in sorted(observed))
        reasons.append(f"Visible sign observed: {signs}. On its own this is non-specific, so no particular "
                       "condition is identified.")
        return ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES, reasons

    blocking = [u for u in uncertain if u.get("blocking", True)]
    if blocking:
        reasons.append("Some observations were uncertain and are not treated as confirmed signs.")
        return ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE, reasons

    if len(assessed_regions) < rules.min_regions_assessed_for_no_abnormality:
        reasons.append(
            f"Only {len(assessed_regions)} body region(s) were clearly visible; "
            f"at least {rules.min_regions_assessed_for_no_abnormality} are needed to report no visible abnormalities."
        )
        return ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE, reasons

    reasons.append("No abnormality was seen in the regions that were clearly visible: "
                   + ", ".join(sorted(assessed_regions)) + ".")
    return ScreeningStatus.NO_VISIBLE_ABNORMALITIES, reasons
