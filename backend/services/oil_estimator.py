"""Oil estimation and oil-yield mathematics (deterministic; no AI involvement).

Three distinct quantities are kept apart and never mixed:
  * estimated live weight  - input to the estimate (kg)
  * estimated extracted oil - a prediction (g via regression, or mL via the legacy assumption)
  * measured initial fat weight / extracted oil weight -> calculated oil yield (%)

Oil Yield (%) = extracted oil weight / initial chicken fat weight x 100
"""
from __future__ import annotations

import json
import math
import os

MODEL_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "oil_model.json")

# --- Legacy ASSUMPTION model (kept from the original app; NOT validated) ----
# oil_ml = weight_kg * 1000 * fat_ratio * rendering_efficiency / density
# These three constants have no verified source or experimental fit.
OIL_FAT_RATIO = 0.10
OIL_RENDERING_EFFICIENCY = 0.80
OIL_DENSITY_G_PER_ML = 0.90
OIL_YIELD_ML_PER_KG = (1000 * OIL_FAT_RATIO * OIL_RENDERING_EFFICIENCY) / OIL_DENSITY_G_PER_ML
MAX_REALISTIC_OIL_ML = 900.0
LEGACY_BASIS = ("Assumption-based (10% fat, 80% rendering efficiency, 0.9 g/mL): not validated "
                "against measured oil. Fit a regression from your own extractions to replace it.")

_UNIT_TO_GRAMS = {"g": 1.0, "kg": 1000.0, "mg": 0.001}


class OilMeasurementError(ValueError):
    """Raised for physically invalid or incomplete experimental measurements."""


def to_grams(value, unit: str = "g") -> float:
    if unit not in _UNIT_TO_GRAMS:
        raise OilMeasurementError(f"Unsupported mass unit '{unit}'. Use g, kg or mg.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise OilMeasurementError("Measurement must be a number.")
    if not math.isfinite(number):
        raise OilMeasurementError("Measurement must be a finite number.")
    return number * _UNIT_TO_GRAMS[unit]


def oil_yield_percent(extracted_oil_g, initial_fat_g) -> float:
    """Oil Yield (%) = (extracted oil weight / initial fat weight) x 100.

    Both inputs are grams. Raises OilMeasurementError rather than returning a
    fabricated value when a measurement is missing or physically impossible.
    """
    if extracted_oil_g is None or initial_fat_g is None:
        raise OilMeasurementError("Both extracted oil weight and initial fat weight are required.")
    oil = to_grams(extracted_oil_g)
    fat = to_grams(initial_fat_g)
    if fat <= 0:
        raise OilMeasurementError("Initial fat weight must be greater than zero.")
    if oil < 0:
        raise OilMeasurementError("Extracted oil weight cannot be negative.")
    if oil > fat * (1 + 1e-9):
        raise OilMeasurementError("Extracted oil weight cannot exceed the initial fat weight.")
    return (oil / fat) * 100.0


def measured_yield_or_none(extracted_oil_g, initial_fat_g) -> float | None:
    """Only computes a yield when BOTH real measurements exist."""
    if extracted_oil_g is None or initial_fat_g is None:
        return None
    return round(oil_yield_percent(extracted_oil_g, initial_fat_g), 2)


def load_model(path: str = MODEL_FILE) -> dict | None:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None


def estimate_oil(weight_kg, weight_error_kg: float | None = None, model: dict | None = None) -> dict:
    """Predict extracted oil from live weight.

    weight_error_kg: absolute error of the weight input (e.g. the weight model's
    validated MAE). Propagated through the linear relation: d(oil) = |slope| * d(weight).
    Returns ``estimated_*`` = None when weight is unavailable (never a default).
    """
    if weight_kg is None or not math.isfinite(float(weight_kg)) or float(weight_kg) <= 0:
        return {"estimated_oil_g": None, "estimated_oil_ml": None, "method": "unavailable",
                "validated": False, "reason": "WEIGHT_UNAVAILABLE", "error_range": None, "basis": None}
    w = float(weight_kg)
    model = model if model is not None else load_model()
    if model:
        lo, hi = model.get("valid_range", {}).get("weight_kg", [0, math.inf])
        if lo <= w <= hi:
            slope, intercept = model["slope_g_per_kg"], model["intercept_g"]
            oil_g = max(0.0, intercept + slope * w)
            rng = None
            if weight_error_kg is not None:
                d = abs(slope) * float(weight_error_kg)
                rng = {"low_g": round(max(0.0, oil_g - d), 1), "high_g": round(oil_g + d, 1),
                       "note": "Propagated from the weight error only; excludes the regression's own error."}
            return {"estimated_oil_g": round(oil_g, 1), "estimated_oil_ml": None,
                    "method": "regression", "validated": False, "reason": None, "error_range": rng,
                    "model_version": model.get("version"), "metrics": model.get("metrics"),
                    "basis": "Regression of extracted oil on live weight fitted to your measured data (experimental)."}
        # outside trained range: fall through to the explicit assumption model
    ml = round(min(w * OIL_YIELD_ML_PER_KG, MAX_REALISTIC_OIL_ML))
    rng = None
    if weight_error_kg is not None:
        d = OIL_YIELD_ML_PER_KG * float(weight_error_kg)
        rng = {"low_ml": round(max(0.0, ml - d)), "high_ml": round(ml + d),
               "note": "Weight error only; the assumed constants carry additional unknown error."}
    return {"estimated_oil_g": None, "estimated_oil_ml": ml, "method": "assumption",
            "validated": False, "reason": None, "error_range": rng, "basis": LEGACY_BASIS}
