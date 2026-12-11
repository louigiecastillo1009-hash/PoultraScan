"""Poultry Health Knowledge Engine: screening for ONE chicken.

Pipeline: validate observations -> normalise terms -> reconcile evidence ->
associate with verified conditions -> rule-based verification -> report.
Output never contains a disease probability or a confirmed diagnosis.
"""
from __future__ import annotations

from pydantic import ValidationError

from schemas.analysis_schema import (
    STATUS_LABELS, ChickenObservation, ObservationStatus, ScreeningStatus, Visibility,
)
from services.health_validator import determine_status
from services.knowledge_loader import KnowledgeBase, load_knowledge
from services.scene_context import RELAXED_POSTURES, interpret_scale_reading, scene_report
from services.symptom_matcher import match_conditions, normalize_symptom

RESCAN_TIPS = [
    "Keep the whole chicken in frame, with the head, comb, wattles and legs visible.",
    "Retake the photo in even daylight and hold the camera steady.",
    "Separate the bird from others so nothing overlaps it.",
]


def _unavailable(kb, message):
    """No usable model output: never fall back to 'healthy'."""
    return _report(kb, ScreeningStatus.RESCAN_REQUIRED, [message], [], [], [], [], [], [], [],
                   [], None, provider_unavailable=True)


def _report(kb, status, reasons, assessed, not_assessed, observations, uncertain, contradictions,
            associations, reported, missing, quality, provider_unavailable=False):
    recs = []
    if status == ScreeningStatus.URGENT_VET_ASSESSMENT:
        recs.append("Isolate the bird from the flock and contact a veterinarian or your local animal health authority now.")
    elif status == ScreeningStatus.FURTHER_EXAMINATION_RECOMMENDED:
        recs.append("Have a veterinarian examine the bird; the listed conditions need laboratory or clinical confirmation.")
    elif status == ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES:
        recs.append("Watch this bird and re-check it. Ask a veterinarian if the sign persists or others appear.")
    seen = set()
    for a in associations:
        if a["veterinary_recommendation"] and a["veterinary_recommendation"] not in seen:
            seen.add(a["veterinary_recommendation"])
            recs.append(a["veterinary_recommendation"])
    return {
        "status": status.value,
        "status_label": STATUS_LABELS[status],
        "reasons": reasons,
        "assessed_regions": sorted(assessed),
        "not_assessed_regions": sorted(not_assessed),
        "observations": observations,
        "uncertain_observations": uncertain,
        "contradictions": contradictions,
        "possible_conditions": associations,
        "farmer_reported": reported,
        "missing_information": missing,
        "recommendations": recs,
        "rescan_instructions": RESCAN_TIPS if status == ScreeningStatus.RESCAN_REQUIRED else [],
        "image_quality": quality,
        "provider_unavailable": provider_unavailable,
        "diagnosis_confirmed": False,
        "disclaimer": kb.rules.disclaimer,
        "knowledge_version": kb.version,
    }


def screen_chicken(raw_observation, farmer_reported: list[str] | None = None,
                   kb: KnowledgeBase | None = None) -> dict:
    kb = kb or load_knowledge()

    if raw_observation is None:
        return _unavailable(kb, "Health analysis was unavailable for this chicken. Please try again later.")
    try:
        obs = (raw_observation if isinstance(raw_observation, ChickenObservation)
               else ChickenObservation.model_validate(raw_observation))
    except ValidationError:
        return _unavailable(kb, "The analysis response was invalid and was discarded. Please rescan.")

    # Farmer-reported items stay separate from AI-observed evidence.
    reported_ids = []
    reported = []
    for raw in farmer_reported or []:
        if raw in kb.reportable and raw not in reported_ids:
            reported_ids.append(raw)
            reported.append({"id": raw, "label": kb.reportable[raw].label, "source": "farmer_reported"})

    visible_regions = {r for r, v in obs.regions.items() if v == Visibility.VISIBLE}
    hidden_regions = {r for r, v in obs.regions.items() if v != Visibility.VISIBLE}
    key = set(kb.rules.key_regions)
    not_assessed = sorted((key - visible_regions))

    observed_ids: set[str] = set()
    not_observed_ids: set[str] = set()
    observations, uncertain, contradictions = [], [], []
    movement_deferred = False

    for o in obs.observations:
        norm = normalize_symptom(o.symptom, kb)
        sid = norm["symptom_id"]
        entry = {"region": o.region, "symptom_id": sid, "raw_term": o.symptom,
                 "label": kb.symptoms[sid].label if sid else o.symptom,
                 "status": o.status.value, "evidence": o.evidence,
                 "normalized_by": norm["method"], "source": "ai_observed"}

        if sid is None:
            entry["status"] = ObservationStatus.UNCERTAIN.value
            entry["note"] = "Term is not in the poultry symptom vocabulary; it was not used."
            entry["blocking"] = False     # nothing recognisable was seen: cannot hide a real sign
            uncertain.append(entry)
            continue
        if norm["method"] == "fuzzy":
            entry["status"] = ObservationStatus.UNCERTAIN.value
            entry["note"] = "Term was only approximately matched; needs confirmation and was not used."
            uncertain.append(entry)
            continue
        if o.status == ObservationStatus.UNCERTAIN:
            uncertain.append(entry)
            continue
        if o.status == ObservationStatus.NOT_VISIBLE:
            observations.append(entry)
            continue

        if (o.status == ObservationStatus.OBSERVED and sid in kb.rules.movement_dependent_symptoms
                and (obs.scene.posture in RELAXED_POSTURES or obs.scene.on_scale)):
            # Sitting/resting (or restrained on a scale) is normal; one photo cannot show movement.
            entry["status"] = ObservationStatus.UNCERTAIN.value
            entry["note"] = (f"'{entry['label']}' cannot be judged from a photo of a sitting or resting "
                             "bird; it was not used. A short video of the bird standing and walking is needed.")
            entry["blocking"] = False     # a photo cannot show movement: it says nothing about other regions
            uncertain.append(entry)
            movement_deferred = True
            continue
        if o.status == ObservationStatus.OBSERVED:
            allowed = kb.symptoms[sid].regions
            if allowed and o.region not in allowed:
                entry["status"] = ObservationStatus.UNCERTAIN.value
                entry["note"] = f"'{entry['label']}' is not applicable to region '{o.region}'."
                contradictions.append(entry["note"])
                uncertain.append(entry)
                continue
            if o.region in hidden_regions:
                entry["status"] = ObservationStatus.UNCERTAIN.value
                entry["note"] = f"Reported as seen in region '{o.region}', which was marked not clearly visible."
                contradictions.append(entry["note"])
                uncertain.append(entry)
                continue
            observed_ids.add(sid)
        else:
            not_observed_ids.add(sid)
        observations.append(entry)

    # Same sign reported both present and absent -> unresolved, not confirmed.
    for sid in observed_ids & not_observed_ids:
        observed_ids.discard(sid)
        msg = f"Conflicting observations for '{kb.symptoms[sid].label}'."
        contradictions.append(msg)
        uncertain.append({"symptom_id": sid, "label": kb.symptoms[sid].label,
                          "status": "UNCERTAIN", "note": msg, "source": "ai_observed"})

    quality = {"usable": obs.image_quality.usable and not obs.image_quality.blurry,
               "issues": obs.image_quality.issues, "note": obs.image_quality.note}

    associations = match_conditions(observed_ids, set(not_assessed), not_observed_ids, kb) if observed_ids else []

    status, reasons = determine_status(
        kb=kb, usable=quality["usable"], chicken_visible=obs.chicken_visible,
        observed=observed_ids, uncertain=uncertain, assessed_regions=visible_regions,
        associations=associations, reported=set(reported_ids),
    )

    region_findings = _region_findings(obs, observations, uncertain, kb)
    missing = []
    if not_assessed and status != ScreeningStatus.RESCAN_REQUIRED:
        missing.append("Regions not clearly visible: " + ", ".join(not_assessed) + ".")
    missing.append("Droppings, breathing sounds, appetite, behaviour and flock history cannot be judged from a photo.")

    report = _report(kb, status, reasons, visible_regions, not_assessed, observations, uncertain,
                     contradictions, associations, reported, missing, quality)
    report["visual_weight_kg"] = obs.visual_weight_kg
    report["region_findings"] = region_findings
    report["assessment_scope"] = "PARTIAL" if not_assessed else "FULL"
    report["scene"] = scene_report(obs.scene, hidden_regions)
    report["scale_reading"] = interpret_scale_reading(obs.scale_reading)
    if movement_deferred:
        report["missing_information"].append(
            "Movement could not be judged from a sitting or resting bird. Record a short video of it standing and walking.")
    return report


def _region_findings(obs, observations, uncertain, kb) -> list[dict]:
    """One meaningful line per key region, so the UI never shows an unexplained blank."""
    flagged = {}
    for o in observations:
        if o.get("status") == ObservationStatus.OBSERVED.value:
            flagged.setdefault(o["region"], []).append(o["label"])
    unsure = {o.get("region") for o in uncertain if o.get("blocking", True) and o.get("region")}
    out = []
    for region in kb.rules.key_regions:
        vis = obs.regions.get(region)
        if vis is None:
            status, text = "NOT_ASSESSED", "Not assessed: the photo did not show this region."
        elif vis == Visibility.NOT_VISIBLE:
            status, text = "NOT_VISIBLE", "Not visible in this photo (hidden or out of frame)."
        elif region in flagged:
            status, text = "POSSIBLE_ABNORMALITY", "Possible abnormality: " + ", ".join(flagged[region]).lower() + "."
        elif region in unsure:
            status, text = "UNCERTAIN", "Something may be present here but it was not clear enough to count."
        elif vis == Visibility.PARTLY_VISIBLE:
            status, text = "PARTLY_VISIBLE", "Only partly visible; no abnormality seen in the part shown."
        else:
            status, text = "NO_VISIBLE_ABNORMALITY", "No visible abnormality."
        out.append({"region": region, "status": status, "text": text})
    return out


def legacy_disease_label(status: str) -> str:
    """Map a screening status onto the legacy ``AIPrediction.disease`` column."""
    return {
        ScreeningStatus.NO_VISIBLE_ABNORMALITIES.value: "HEALTHY",
        ScreeningStatus.POSSIBLE_VISIBLE_ABNORMALITIES.value: "POSSIBLE_ABNORMALITY",
        ScreeningStatus.FURTHER_EXAMINATION_RECOMMENDED.value: "FURTHER_EXAMINATION",
        ScreeningStatus.URGENT_VET_ASSESSMENT.value: "URGENT_VET_ASSESSMENT",
        ScreeningStatus.INSUFFICIENT_VISUAL_EVIDENCE.value: "INSUFFICIENT_EVIDENCE",
        ScreeningStatus.RESCAN_REQUIRED.value: "CANNOT_ASSESS",
    }[status]


def summarize_screening(screening: dict) -> str:
    """Deterministic farmer-facing summary (no provider request needed)."""
    parts = [screening["status_label"] + "."]
    parts.extend(screening["reasons"][:2])
    if screening["possible_conditions"]:
        parts.append("Listed in the references for: "
                     + ", ".join(c["name"] for c in screening["possible_conditions"][:3])
                     + ". This is not a diagnosis.")
    if screening["recommendations"]:
        parts.append(screening["recommendations"][0])
    return " ".join(parts)[:900]
