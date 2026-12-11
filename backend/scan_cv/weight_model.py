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
_cache: dict = {"mtime": None, "model": None}


def load_model(path: str = MODEL_FILE) -> dict | None:
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        _cache.update(mtime=None, model=None)
        return None
    if _cache["mtime"] != mtime:
        with open(path, "r", encoding="utf-8") as fh:
            _cache.update(mtime=mtime, model=json.load(fh))
    return _cache["model"]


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
    log_w = (model["intercept"] + model["coef_log_length"] * math.log(length)
             + model["coef_log_width"] * math.log(width))
    return {"weight_kg": round(math.exp(log_w), 3), "method": "calibrated_regression",
            "model_version": model.get("version"), "reason": None,
            "experimental": bool(model.get("experimental", True)),
            "metrics": model.get("metrics")}
