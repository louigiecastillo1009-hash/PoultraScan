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
# RETIRED from active prediction: estimate_oil() no longer falls back to it (it returns the research regression in
# services.fat_oil_engine, or "unavailable"). The constants remain only so older code/history that refers to them
# still imports; scans stored with oil_method == "assumption" keep that provenance and are never rewritten.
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


MIN_TRAINING_CHICKENS = 20
_problems: list[str] = []


def model_problems(model) -> list[str]:
    """Why an oil_model.json must NOT be activated (empty list = valid and supported)."""
    if not isinstance(model, dict):
        return ["not a JSON object"]
    problems = []
    for key in ("slope_g_per_kg", "intercept_g"):
        value = model.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            problems.append(f"{key} missing or not a finite number")
    rng = (model.get("valid_range") or {}).get("weight_kg")
    if not (isinstance(rng, (list, tuple)) and len(rng) == 2 and all(isinstance(v, (int, float)) for v in rng)
            and 0 < rng[0] < rng[1]):
        problems.append("valid_range.weight_kg must be [low, high] with 0 < low < high")
    chickens = (model.get("trained_on") or {}).get("chickens")
    if not isinstance(chickens, int) or chickens < MIN_TRAINING_CHICKENS:
        problems.append(f"trained on fewer than {MIN_TRAINING_CHICKENS} distinct chickens")
    r2 = (((model.get("metrics") or {}).get("grouped_cv")) or {}).get("r2")
    if not isinstance(r2, (int, float)) or not math.isfinite(r2) or r2 <= 0:
        problems.append("held-out R2 missing or not above 0")
    return problems


def last_problems() -> list[str]:
    return list(_problems)


def load_model(path: str = MODEL_FILE) -> dict | None:
    """The active oil regression, or None. A malformed or unsupported artifact is never activated."""
    _problems.clear()
    try:
        with open(path, "r", encoding="utf-8") as fh:
            candidate = json.load(fh)
    except OSError:
        return None
    except ValueError:
        _problems.append("file could not be read as JSON")
        return None
    _problems.extend(model_problems(candidate))
    return None if _problems else candidate


def estimate_oil(weight_kg, weight_error_kg: float | None = None, model: dict | None = None,
                 weight_source: str | None = None) -> dict:
    """Predict extractable oil (and collected fat) from the finalized live weight.

    Order: (1) an approved >=20-chicken ``oil_model.json`` inside its trained range (unchanged behaviour);
    (2) otherwise the experimental research regression (services.fat_oil_engine) inside ITS supported range;
    (3) otherwise "unavailable" with a reason. The old fixed 10% fat / 80% rendering assumption is never used.

    weight_error_kg: absolute error of the weight input; propagated linearly (|slope| x error).
    weight_source: the weight method that produced weight_kg (scale_reading, user_measured, ...), carried into the
    result so experimental weights are labelled experimental.
    """
    from services import fat_oil_engine
    w = fat_oil_engine.parse_weight(weight_kg)
    if w is None:
        return {"estimated_oil_g": None, "estimated_oil_ml": None, "method": "unavailable",
                "validated": False, "reason": "WEIGHT_UNAVAILABLE", "error_range": None, "basis": None,
                "estimated_fat_g": None, "status": "WEIGHT_UNAVAILABLE", "weight_source": weight_source}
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
                    "estimated_fat_g": None, "status": "OK", "weight_source": weight_source,
                    "basis": "Regression of extracted oil on live weight fitted to your measured data (experimental)."}
    return fat_oil_engine.estimate_fat_oil(w, weight_error_kg, weight_source)
