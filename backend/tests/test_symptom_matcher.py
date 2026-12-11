"""Symptom normalisation and condition association (offline, deterministic)."""
import pytest

from services.knowledge_loader import load_knowledge, validate_integrity
from services.symptom_matcher import match_conditions, normalize_symptom

KB = load_knowledge()


def test_knowledge_base_is_internally_consistent_and_every_link_cites_a_verified_source():
    assert validate_integrity(KB) == []
    for cond in KB.verified_conditions():
        for link in cond.visible_links:
            ref = KB.verified_reference(link.ref)
            assert ref and ref.url.startswith("https://") and ref.retrieved


def test_pending_review_records_never_associate():
    heat = KB.conditions["HEAT_STRESS"]
    assert heat.status == "pending_review" and heat.visible_links == []
    assert "HEAT_STRESS" not in {c.id for c in KB.verified_conditions()}
    assert KB.references["bai_ph"].status == "pending_review"
    # a pending reference can never back a link
    assert KB.verified_reference("woah_fowlpox") is None


@pytest.mark.parametrize("raw,expected,method", [
    ("EYE_DISCHARGE", "EYE_DISCHARGE", "exact"),
    ("eye discharge", "EYE_DISCHARGE", "exact"),
    ("Twisted Neck", "TORTICOLLIS", "alias"),
    ("walking on hocks", "WALKING_ON_HOCKS", "exact"),
])
def test_exact_and_alias_normalisation(raw, expected, method):
    out = normalize_symptom(raw, KB)
    assert out["symptom_id"] == expected and out["method"] == method


def test_fuzzy_is_flagged_and_unknown_terms_stay_unknown():
    assert normalize_symptom("swolen wattels", KB)["method"] in ("fuzzy", "none")
    assert normalize_symptom("purple elephant", KB) == {"symptom_id": None, "method": "none", "score": 0}
    assert normalize_symptom("", KB)["symptom_id"] is None


def test_single_nonspecific_sign_does_not_implicate_any_condition():
    assert match_conditions({"FEATHERS_RUFFLED"}, set(), set(), KB) == []
    assert match_conditions({"HUNCHED_LISTLESS_POSTURE"}, set(), set(), KB) == []


def test_suggestive_sign_associates_with_cited_references_and_is_never_confirmed():
    hits = match_conditions({"CURLED_TOES"}, set(), set(), KB)
    assert [h["condition_id"] for h in hits] == ["NUTRITIONAL_DEFICIENCY"]
    assert hits[0]["confirmed"] is False
    assert hits[0]["references"] and hits[0]["references"][0]["url"].startswith("https://www.merckvetmanual.com")
    assert "probab" not in str(hits[0]).lower().replace("not a probability", "")


def test_multiple_explanations_stay_distinguishable():
    names = {h["condition_id"] for h in match_conditions({"FACE_OR_HEAD_SWELLING"}, set(), set(), KB)}
    assert {"INFECTIOUS_CORYZA", "AVIAN_INFLUENZA", "NEWCASTLE_DISEASE"} <= names


def test_missing_information_is_reported_not_treated_as_negative():
    hit = match_conditions({"EYE_SWOLLEN_OR_CLOSED"}, {"head", "nostrils"}, set(), KB)
    coryza = next(h for h in hit if h["condition_id"] == "INFECTIOUS_CORYZA")
    assert "Swelling of the face or head" in coryza["not_assessable_signs"]
    assert "Nasal discharge" in coryza["not_assessable_signs"]
    # an explicitly NOT observed sign is not listed as missing
    hit = match_conditions({"EYE_SWOLLEN_OR_CLOSED"}, {"head"}, {"FACE_OR_HEAD_SWELLING"}, KB)
    coryza = next(h for h in hit if h["condition_id"] == "INFECTIOUS_CORYZA")
    assert "Swelling of the face or head" not in coryza["not_assessable_signs"]
