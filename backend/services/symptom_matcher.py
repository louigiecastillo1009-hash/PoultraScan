"""Deterministic symptom normalisation and condition association.

Rules that are enforced here, not left to a prompt:
* RapidFuzz only normalises a symptom NAME to a vocabulary id; a fuzzy-normalised
  term is returned as ``needs_confirmation`` and never counts as an observed sign.
* The number of matched signs ranks results for retrieval; it is not a
  probability and is never presented as one.
* Missing information is never treated as negative evidence.
"""
from __future__ import annotations

import re

from rapidfuzz import fuzz, process

from services.knowledge_loader import KnowledgeBase, load_knowledge


def _clean(text: str) -> str:
    return re.sub(r"[\s_\-]+", " ", (text or "").strip().lower())


def normalize_symptom(raw: str, kb: KnowledgeBase | None = None) -> dict:
    """Return {symptom_id, method} where method is exact|alias|fuzzy|none."""
    kb = kb or load_knowledge()
    cleaned = _clean(raw)
    if not cleaned:
        return {"symptom_id": None, "method": "none", "score": 0}
    by_id = {_clean(sid): sid for sid in kb.symptoms}
    if cleaned in by_id:
        return {"symptom_id": by_id[cleaned], "method": "exact", "score": 100}
    aliases = {_clean(a): sid for a, sid in kb.aliases.items()}
    if cleaned in aliases:
        return {"symptom_id": aliases[cleaned], "method": "alias", "score": 100}
    # Fuzzy: candidates are alias phrases and symptom labels only.
    choices = {**aliases, **{_clean(s.label): s.id for s in kb.symptoms.values()}}
    hit = process.extractOne(cleaned, list(choices), scorer=fuzz.WRatio,
                             score_cutoff=kb.rules.fuzzy_match_threshold)
    if hit:
        return {"symptom_id": choices[hit[0]], "method": "fuzzy", "score": round(hit[1], 1)}
    return {"symptom_id": None, "method": "none", "score": 0}


def match_conditions(observed: set[str], not_visible_regions: set[str],
                     not_observed: set[str], kb: KnowledgeBase | None = None) -> list[dict]:
    """Associate OBSERVED symptom ids with verified conditions (information retrieval)."""
    kb = kb or load_knowledge()
    results = []
    for cond in kb.verified_conditions():
        links = {link.symptom: link for link in cond.visible_links}
        matched = sorted(observed & links.keys())
        if not matched:
            continue
        has_distinguishing = any(kb.symptoms[s].specificity in ("suggestive", "specific") for s in matched)
        if not has_distinguishing and len(matched) < kb.rules.association_min_specific_or_count:
            continue  # one nonspecific sign never implicates a condition
        # Signs this condition lists that could not be assessed (missing info, not negative evidence).
        missing = sorted(
            s for s in links
            if s not in observed and s not in not_observed
            and any(r in not_visible_regions for r in kb.symptoms[s].regions)
        )
        refs = []
        for rid in cond.references:
            ref = kb.verified_reference(rid)
            if ref:
                refs.append({"id": ref.id, "title": ref.title, "url": ref.url, "publisher": ref.publisher})
        results.append({
            "condition_id": cond.id,
            "name": cond.name,
            "matched_symptoms": [{"id": s, "label": kb.symptoms[s].label, "support": links[s].support}
                                 for s in matched],
            "match_count": len(matched),          # retrieval relevance ONLY, not a probability
            "not_assessable_signs": [kb.symptoms[s].label for s in missing],
            "nonvisual_signs_to_check": cond.nonvisual_signs,
            "limitations": cond.screening_limitations,
            "veterinary_recommendation": cond.veterinary_recommendation,
            "differentials": [kb.conditions[d].name for d in cond.differentials if d in kb.conditions],
            "notifiable_note": cond.notifiable_note,
            "references": refs,
            "confirmed": False,  # image analysis can never confirm a diagnosis
        })
    results.sort(key=lambda r: (-r["match_count"], r["name"]))
    return results
