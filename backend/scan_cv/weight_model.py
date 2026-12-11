"""Calibrated weight prediction.

A model exists only when ``models/weight_model.json`` was produced by
``scripts/fit_weight_model.py`` from REAL scale-weighed data. There are no
built-in coefficients: without that file, prediction returns None with an
explicit reason. Nothing is guessed.
"""
from __future__ import annotations

import json
import math
import os

MODEL_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "weight_model.json")
MIN_TRAINING_CHICKENS = 20     # fewer distinct birds cannot support a regression for a whole flock
_cache: dict = {"key": None, "model": None, "problems": []}


def model_problems(model) -> list[str]:
    """Why this artifact must NOT be activated. Empty list = structurally valid and supported."""
    if not isinstance(model, dict):
        return ["not a JSON object"]
    problems = []
    for key in ("intercept", "coef_log_length", "coef_log_width"):
        value = model.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
            problems.append(f"{key} missing or not a finite number")
    rng = (model.get("valid_range") or {}).get("length_cm")
    if not (isinstance(rng, (list, tuple)) and len(rng) == 2 and all(isinstance(v, (int, float)) for v in rng)
            and 0 < rng[0] < rng[1]):
        problems.append("valid_range.length_cm must be [low, high] with 0 < low < high")
    chickens = (model.get("trained_on") or {}).get("chickens")
    if not isinstance(chickens, int) or chickens < MIN_TRAINING_CHICKENS:
        problems.append(f"trained on fewer than {MIN_TRAINING_CHICKENS} distinct chickens")
    cv = ((model.get("metrics") or {}).get("grouped_cv")) or {}
    r2, mape = cv.get("r2"), cv.get("mape_pct")
    if not isinstance(r2, (int, float)) or not math.isfinite(r2) or r2 <= 0:
        problems.append("held-out R2 missing or not above 0 (the model is no better than the average weight)")
    if not isinstance(mape, (int, float)) or not math.isfinite(mape):
        problems.append("held-out MAPE missing")
    return problems


def load_model(path: str = MODEL_FILE) -> dict | None:
    """The active weight model, or None. A malformed or unsupported artifact is never activated."""
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        _cache.update(key=None, model=None, problems=[])
        return None
    if _cache["key"] != (path, mtime):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                candidate = json.load(fh)
            problems = model_problems(candidate)
        except (OSError, ValueError):
            candidate, problems = None, ["file could not be read as JSON"]
        _cache.update(key=(path, mtime), model=None if problems else candidate, problems=problems)
    return _cache["model"]


def last_problems() -> list[str]:
    """Reasons the artifact on disk was rejected (empty when none or when it is active)."""
    return list(_cache["problems"])


def _unavailable(model, reason):
    return {"weight_kg": None, "method": "unavailable",
            "model_version": model.get("version") if model else None, "reason": reason}


def predict_weight(features: dict, model: dict | None = None) -> dict:
    model = model if model is not None else load_model()
    if model is None:
        return _unavailable(None, "MODEL_NOT_TRAINED")
    length, width = features.get("body_length_cm"), features.get("body_width_cm")
    if not length or not width:
        return _unavailable(model, "CALIBRATION_REQUIRED")
    lo, hi = model.get("valid_range", {}).get("length_cm", [0, math.inf])
    if not lo <= length <= hi:
        return _unavailable(model, "OUTSIDE_TRAINED_RANGE")
    wlo, whi = model.get("valid_range", {}).get("width_cm", [0, math.inf])
    if not wlo <= width <= whi:
        return _unavailable(model, "OUTSIDE_TRAINED_RANGE")      # extrapolating width is as unsafe as length
    log_w = (model["intercept"] + model["coef_log_length"] * math.log(length)
             + model["coef_log_width"] * math.log(width))
    return {"weight_kg": round(math.exp(log_w), 3), "method": "calibrated_regression",
            "model_version": model.get("version"), "reason": None,
            "experimental": bool(model.get("experimental", True)),
            "metrics": model.get("metrics")}
