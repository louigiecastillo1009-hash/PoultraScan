"""The researchers' original fat/oil formulas and documented constants, in ONE place.

    Oil Yield (%)   = Extracted Oil Mass (g) / Collected Fat Mass (g) x 100        (individual, never averaged)
    Oil Volume (mL) = Extracted Oil Mass (g) / Oil Density (g/mL)

OIL_DENSITY_G_PER_ML is the researchers' documented conversion assumption, not a measured density. The average oil
yield is deliberately NOT here and is not used by any prediction: oil is predicted directly from live weight.

EXPERIMENTAL_RANGE below is an OPERATIONAL bound for development/research use of the extrapolated (allometric)
estimate. It is not a scientific validation range: the models were fitted to chickens of 1.6-2.5 kg only.
"""
from __future__ import annotations

OIL_DENSITY_G_PER_ML = 0.91
OBSERVED_RESEARCH_RANGE_KG = (1.6, 2.5)        # the five researcher chickens: the only weights with measurements

# Evidence for the operational experimental range (application data, not fat/oil measurements):
#   lightest scale-verified live weight in the app's labelled photos = 0.936 kg (labels.csv, VERIFIED)
#   heaviest labelled live weight in the weight dataset (Kaggle)       = 2.995 kg
# A 15 % margin beyond those extremes avoids cutting ordinary scans at the observed extremes. Both values are
# recorded in the model artifacts together with this rule; override with the environment variables
# EXPERIMENTAL_FAT_OIL_MIN_KG / EXPERIMENTAL_FAT_OIL_MAX_KG.
APP_WEIGHT_EVIDENCE = {"lightest_scale_verified_kg": 0.936, "heaviest_labelled_kg": 2.995, "margin": 0.15}


def experimental_range_kg(evidence: dict = APP_WEIGHT_EVIDENCE) -> tuple[float, float]:
    m = evidence["margin"]
    return (round(evidence["lightest_scale_verified_kg"] * (1 - m), 1),
            round(evidence["heaviest_labelled_kg"] * (1 + m), 1))


EXPERIMENTAL_RANGE_KG = experimental_range_kg()   # (0.8, 3.4)


def oil_volume_ml(oil_g, density_g_per_ml: float = OIL_DENSITY_G_PER_ML):
    return oil_g / density_g_per_ml


def individual_yield_pct(oil_g, fat_g):
    """Individual estimated yield from the two INDIVIDUAL predictions (never a fixed or averaged yield)."""
    if hasattr(fat_g, "__len__"):          # arrays (offline training/benchmarks)
        return oil_g / fat_g * 100.0
    return None if not fat_g or fat_g <= 0 else oil_g / fat_g * 100.0


# ---- weight preprocessing for the fat/oil regression (the ONE place this rule lives) --------------------------------
from decimal import ROUND_DOWN, Decimal, InvalidOperation  # noqa: E402

WEIGHT_PROCESSING_METHOD = "truncate_one_decimal"


def truncate_weight_kg(weight_kg) -> Decimal:
    """Truncate (never round) a live weight to one decimal place with exact decimal arithmetic.

    1.962 -> 1.9, 1.999 -> 1.9, 2.599 -> 2.5. Raises ValueError for non-finite, non-positive, non-numeric values and
    for positive values that truncate to zero (e.g. 0.09). Idempotent: truncating an already truncated weight is a
    no-op, but callers must still apply it exactly once, to the raw weight."""
    if isinstance(weight_kg, bool) or weight_kg is None:
        raise ValueError("Invalid chicken weight")
    try:
        value = Decimal(str(weight_kg))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid chicken weight") from None
    if not value.is_finite() or value <= 0:
        raise ValueError("Invalid chicken weight")
    out = value.quantize(Decimal("0.1"), rounding=ROUND_DOWN)
    if out <= 0:
        raise ValueError("Chicken weight is below 0.1 kg after truncation")
    return out


def oil_mass_from_yield(fat_g, yield_pct):
    """Researchers' formula rearranged: Oil (g) = Collected fat (g) x Individual yield (%) / 100."""
    return fat_g * yield_pct / 100.0
