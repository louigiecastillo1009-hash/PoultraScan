# Poultry Health Knowledge Engine (PHKE) data

Local, read-only JSON loaded by `services/knowledge_loader.py` (validated with Pydantic at startup;
`validate_integrity` fails loudly if any disease-sign link cites a missing or unverified source).

| File | Content |
|---|---|
| `scientific_references.json` | Sources with title, URL, publisher, retrieval date, `verified` / `pending_review`, and what each page supports |
| `poultry_symptoms.json` | 33 photo-visible sign ids (region, specificity) + 9 farmer-reportable non-visual signs |
| `symptom_aliases.json` | Name normalisation hints (never create disease links) |
| `poultry_diseases.json` | Conditions: sign links (each with a verified source), non-visual signs, limitations, vet advice |
| `screening_rules.json` | Urgent/min-region thresholds. **`pending_review`**: needs veterinarian sign-off |
| `healthy_indicators.json` | Normal-characteristic notes. **`pending_review`**, not used by any logic |

## Provenance

Pages were fetched and read on **2026-12-11**; only facts the page states were recorded. Primary source:
Merck Veterinary Manual (Poultry). WOAH pages for avian influenza and Newcastle disease were also read.

Not verified (recorded honestly rather than filled in):
- **Heat stress**: no Merck/other page found; condition is `pending_review` and associates nothing.
- **Philippines Bureau of Animal Industry** (`bai.da.gov.ph`): host did not resolve.
- **WOAH fowl pox** page loaded but had no disease text.
- No FAO, university-extension or peer-reviewed second source has been verified yet.

## Editing rules

1. A sign link may only cite a reference whose `status` is `verified`.
2. Add a source by reading the page, then record title, exact URL, date and the supported finding.
3. After editing run `pytest tests/test_symptom_matcher.py`. The version string changes automatically.
4. Rules and associations are screening aids. They have not been validated by a veterinarian.
