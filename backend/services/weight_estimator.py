"""Weight estimation facade over the calibrated regression (scan_cv.weight_model).

Adds the model's validated error (MAE, from grouped cross-validation) so callers
such as the oil estimator can propagate it. Without a fitted model every field
is None and the method is 'unavailable'; nothing is guessed.
"""
from __future__ import annotations

from scan_cv.weight_model import load_model, predict_weight


def estimate_weight(features: dict) -> dict:
    result = predict_weight(features)
    model = load_model()
    cv = ((model or {}).get("metrics") or {}).get("grouped_cv") or {}
    result["error_mae_kg"] = cv.get("mae_kg") if result.get("weight_kg") is not None else None
    result["validated"] = False  # stays False until independently tested on held-out birds
    return result
