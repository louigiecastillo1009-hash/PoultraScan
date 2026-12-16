"""Poultry Health Knowledge Engine (PHKE) storage layer.

Loads the local JSON knowledge base once, validates it with Pydantic and
exposes read-only lookups. Only records marked ``verified`` take part in
condition association; ``pending_review`` records are kept for transparency
but never used to associate a sign with a condition.
"""
from __future__ import annotations

import hashlib
import json
import os
from functools import lru_cache
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

KB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
FILES = ("scientific_references.json", "poultry_symptoms.json", "symptom_aliases.json",
         "poultry_diseases.json", "healthy_indicators.json", "screening_rules.json")


class Reference(BaseModel):
    id: str
    title: str
    publisher: str
    url: str
    status: str
    retrieved: str
    supports: str = ""


class Symptom(BaseModel):
    id: str
    label: str
    regions: list[str] = Field(default_factory=list)
    specificity: str = "nonspecific"  # nonspecific | suggestive | specific
    visual: bool = True
    description: str = ""


class VisibleLink(BaseModel):
    symptom: str
    ref: str
    support: str


class Condition(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    status: str
    visible_links: list[VisibleLink] = Field(default_factory=list)
    nonvisual_signs: list[str] = Field(default_factory=list)
    screening_limitations: list[str] = Field(default_factory=list)
    veterinary_recommendation: str = ""
    urgent_note: Optional[str] = None
    differentials: list[str] = Field(default_factory=list)
    notifiable_note: Optional[str] = None
    references: list[str] = Field(default_factory=list)


class Rules(BaseModel):
    model_config = ConfigDict(extra="ignore")
    rules_status: str = "pending_review"
    key_regions: list[str]
    min_regions_assessed_for_no_abnormality: int
    allow_partial_coverage: bool = False
    min_regions_including_partial: int = 4
    min_clearly_visible_with_partial: int = 2
    min_region_groups: int = 2
    region_groups: dict[str, list[str]] = {}
    normal_variation_prone_symptoms: list[str] = []
    normal_variation_needs_second_look: list[str] = []
    non_target_causes: list[str] = []
    fuzzy_match_threshold: int
    urgent_visible_any: list[str]
    urgent_visible_combinations: list[list[str]]
    urgent_reported_any: list[str]
    urgent_rule_references: list[str]
    association_min_specific_or_count: int
    movement_dependent_symptoms: list[str] = []
    disclaimer: str


class KnowledgeBase(BaseModel):
    version: str
    references: dict[str, Reference]
    symptoms: dict[str, Symptom]
    reportable: dict[str, Symptom]
    aliases: dict[str, str]
    conditions: dict[str, Condition]
    rules: Rules

    def verified_conditions(self) -> list[Condition]:
        return [c for c in self.conditions.values() if c.status == "verified" and c.visible_links]

    def verified_reference(self, ref_id: str) -> Optional[Reference]:
        ref = self.references.get(ref_id)
        return ref if ref and ref.status == "verified" else None


def _read(name: str) -> dict:
    with open(os.path.join(KB_DIR, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache(maxsize=1)
def load_knowledge() -> KnowledgeBase:
    """Cached; call ``load_knowledge.cache_clear()`` after editing files."""
    digest = hashlib.sha1()
    for name in FILES:
        with open(os.path.join(KB_DIR, name), "rb") as fh:
            digest.update(fh.read())
    refs_doc, sym_doc, alias_doc, dis_doc, _healthy, rules_doc = (_read(n) for n in FILES)
    kb = KnowledgeBase(
        version=f"phke-{refs_doc['kb_meta']['retrieved']}-{digest.hexdigest()[:8]}",
        references={r["id"]: Reference(**r) for r in refs_doc["references"]},
        symptoms={s["id"]: Symptom(**s) for s in sym_doc["symptoms"]},
        reportable={s["id"]: Symptom(**{**s, "regions": []}) for s in sym_doc["farmer_reportable"]},
        aliases={k.lower(): v for k, v in alias_doc["aliases"].items()},
        conditions={c["id"]: Condition(**c) for c in dis_doc["conditions"]},
        rules=Rules(**rules_doc),
    )
    problems = validate_integrity(kb)
    if problems:
        raise ValueError("Knowledge base integrity errors: " + "; ".join(problems))
    return kb


def validate_integrity(kb: KnowledgeBase) -> list[str]:
    """Every link must point at a known symptom and a *verified* reference."""
    problems = []
    for alias, target in kb.aliases.items():
        if target not in kb.symptoms:
            problems.append(f"alias '{alias}' -> unknown symptom {target}")
    for cond in kb.conditions.values():
        for link in cond.visible_links:
            if link.symptom not in kb.symptoms:
                problems.append(f"{cond.id}: unknown symptom {link.symptom}")
            if kb.verified_reference(link.ref) is None:
                problems.append(f"{cond.id}: link {link.symptom} cites unverified reference {link.ref}")
        for diff in cond.differentials:
            if diff not in kb.conditions:
                problems.append(f"{cond.id}: unknown differential {diff}")
    for sid in kb.rules.urgent_visible_any + [s for combo in kb.rules.urgent_visible_combinations for s in combo]:
        if sid not in kb.symptoms:
            problems.append(f"rules: unknown urgent symptom {sid}")
    for sid in kb.rules.urgent_reported_any:
        if sid not in kb.reportable:
            problems.append(f"rules: unknown reportable symptom {sid}")
    for rid in kb.rules.urgent_rule_references:
        if kb.verified_reference(rid) is None:
            problems.append(f"rules: unverified reference {rid}")
    return problems
