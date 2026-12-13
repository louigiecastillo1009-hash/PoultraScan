"""Experimental collected-fat and extractable-oil estimation from live weight (runtime, constant-time).

What this is: two SEPARATE linear regressions fitted offline (scripts/fit_fat_oil_models.py) to the researchers'
measured collected fat and extracted oil of five chickens. At scan time it is two multiplications and an addition.
What this is NOT: the camera does not observe internal fat. The weight comes from the existing authoritative weight
selection (services.weight_selection); this module never estimates weight, calls no AI provider and loads no model
framework or dataset. Oil is predicted DIRECTLY from weight (never fat x an average yield); volume = oil / the
research density. Nothing is clamped or extrapolated: out-of-range or physically inconsistent results are withheld.

Switch off with FAT_OIL_ESTIMATION_ENABLED=false (oil/fat then report "unavailable"; scanning is unaffected).
"""
from __future__ import annotations

import json
import math
import os
import threading

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
FAT_FILE = os.path.join(MODEL_DIR, "fat", "experimental_fat_model.json")
OIL_FILE = os.path.join(MODEL_DIR, "oil", "experimental_oil_model.json")
PREDICTION_METHOD = "research_regression"
USER_NOTE = "Estimated from research data. Actual extraction results may vary."
_OK_STATUSES = ("experimental", "approved")
_MEASURED_METHODS = ("user_measured", "scale_reading")

_cache: dict = {}
_lock = threading.Lock()


def enabled() -> bool:
    return os.getenv("FAT_OIL_ESTIMATION_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")


def _finite(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def artifact_problems(model, task: str) -> list[str]:
    """Why an artifact must NOT be used (empty = usable)."""
    if not isinstance(model, dict):
        return ["not a JSON object"]
    p = []
    if model.get("approval_status") not in _OK_STATUSES:
        p.append("approval_status must be 'experimental' or 'approved'")
    if not _finite(model.get("intercept")):
        p.append("intercept missing or not finite")
    coef = (model.get("coefficients") or {}).get("live_weight_kg")
    if not _finite(coef):
        p.append("coefficients.live_weight_kg missing or not finite")
    rng = (model.get("supported_input_range") or {}).get("live_weight_kg")
    if not (isinstance(rng, list) and len(rng) == 2 and all(_finite(v) for v in rng) and 0 < rng[0] < rng[1]):
        p.append("supported_input_range.live_weight_kg must be [low, high] with 0 < low < high")
    if not isinstance(model.get("sample_count"), int) or model["sample_count"] < 1:
        p.append("sample_count missing")
    if task == "oil":
        d = model.get("research_density_g_per_ml")
        if not (_finite(d) and d > 0):
            p.append("research_density_g_per_ml must be a positive finite number")
    return p


def _read(path: str, task: str):
    try:
        with open(path, encoding="utf-8") as fh:
            model = json.load(fh)
    except OSError:
        return None, ["artifact file not found"]
    except ValueError:
        return None, ["artifact is not valid JSON"]
    problems = artifact_problems(model, task)
    return (None if problems else model), problems


def load_models(fat_path: str = FAT_FILE, oil_path: str = OIL_FILE, use_cache: bool = True) -> dict:
    """{'fat': model|None, 'oil': model|None, 'problems': {...}}. Cached after the first read."""
    key = (fat_path, oil_path)
    if use_cache and key in _cache:
        return _cache[key]
    with _lock:
        fat, fp = _read(fat_path, "fat")
        oil, op = _read(oil_path, "oil")
        _cache[key] = loaded = {"fat": fat, "oil": oil, "problems": {"fat": fp, "oil": op}}
        return loaded


def reset_cache() -> None:
    _cache.clear()


def parse_weight(weight_kg) -> float | None:
    if weight_kg is None or isinstance(weight_kg, bool):
        return None
    try:
        w = float(weight_kg)
    except (TypeError, ValueError):
        return None
    return w if math.isfinite(w) and w > 0 else None


def weight_provenance(weight_source: str | None) -> str:
    """measured | experimental_predicted | unspecified (no 'approved predicted' weight source exists yet)."""
    if weight_source in _MEASURED_METHODS:
        return "measured"
    return "experimental_predicted" if weight_source else "unspecified"


def consistency_problems(weight_kg: float, fat_g: float, oil_g: float, density: float) -> list[str]:
    """Physical/mathematical sanity checks. Values are never clamped to pass them."""
    p = []
    if not (_finite(fat_g) and _finite(oil_g)):
        return ["non-finite fat or oil prediction"]
    if not (_finite(density) and density > 0):
        p.append("oil density is not positive and finite")
    if fat_g < 0:
        p.append("predicted collected fat is negative")
    if oil_g < 0:
        p.append("predicted extracted oil is negative")
    if fat_g > weight_kg * 1000.0:
        p.append("predicted collected fat exceeds live body mass")
    if oil_g > fat_g:
        p.append("predicted extracted oil exceeds predicted collected fat")
    if not p and fat_g > 0:
        y = oil_g / fat_g * 100.0
        if not (0.0 <= y <= 100.0):
            p.append("derived individual oil yield is outside 0-100%")
    return p


def _unavailable(status: str, reason: str, weight_source=None, detail=None, models=None, supported=None) -> dict:
    return {
        "estimated_fat_g": None, "estimated_oil_g": None, "estimated_oil_ml": None,
        "individual_yield_estimate_pct": None, "method": "unavailable", "prediction_method": PREDICTION_METHOD,
        "validated": False, "status": status, "reason": reason, "diagnostic": detail,
        "error_range": None, "basis": None, "model_status": None, "experimental": None,
        "weight_source": weight_source, "weight_provenance": weight_provenance(weight_source),
        "supported_weight_range_kg": supported, "density_g_ml": None, "training_sample_count": None,
        "fat_model_version": None, "oil_model_version": None,
    }


def estimate_fat_oil(weight_kg, weight_error_kg: float | None = None, weight_source: str | None = None,
                     models: dict | None = None) -> dict:
    """Collected-fat and extractable-oil estimate for a finalized live weight. Never raises, never fabricates."""
    w = parse_weight(weight_kg)
    if w is None:
        return _unavailable("WEIGHT_UNAVAILABLE", "WEIGHT_UNAVAILABLE", weight_source)
    if not enabled():
        return _unavailable("DISABLED", "OIL_MODEL_UNAVAILABLE", weight_source, "FAT_OIL_ESTIMATION_ENABLED is off")
    m = models if models is not None else load_models()
    fat_m, oil_m = m.get("fat"), m.get("oil")
    if fat_m is None or oil_m is None:
        return _unavailable("MODEL_UNAVAILABLE", "OIL_MODEL_UNAVAILABLE", weight_source,
                            json.dumps(m.get("problems", {})))
    lo = max(fat_m["supported_input_range"]["live_weight_kg"][0], oil_m["supported_input_range"]["live_weight_kg"][0])
    hi = min(fat_m["supported_input_range"]["live_weight_kg"][1], oil_m["supported_input_range"]["live_weight_kg"][1])
    supported = {"min": lo, "max": hi}
    if not lo <= w <= hi:
        return _unavailable("OUT_OF_SUPPORTED_RANGE", "OIL_OUT_OF_RANGE", weight_source,
                            f"{w} kg outside {lo}-{hi} kg", supported=supported)
    fat_g = fat_m["intercept"] + fat_m["coefficients"]["live_weight_kg"] * w
    oil_g = oil_m["intercept"] + oil_m["coefficients"]["live_weight_kg"] * w
    density = oil_m["research_density_g_per_ml"]
    problems = consistency_problems(w, fat_g, oil_g, density)
    if problems:
        return _unavailable("INCONSISTENT", "OIL_INCONSISTENT", weight_source, "; ".join(problems), supported=supported)
    prov = weight_provenance(weight_source)
    experimental = fat_m["approval_status"] != "approved" or oil_m["approval_status"] != "approved" \
        or prov == "experimental_predicted"
    rng = None
    if weight_error_kg is not None and _finite(weight_error_kg) and weight_error_kg >= 0:
        d_oil = abs(oil_m["coefficients"]["live_weight_kg"]) * weight_error_kg
        d_fat = abs(fat_m["coefficients"]["live_weight_kg"]) * weight_error_kg
        rng = {"low_g": round(max(0.0, oil_g - d_oil), 1), "high_g": round(oil_g + d_oil, 1),
               "fat_low_g": round(max(0.0, fat_g - d_fat), 1), "fat_high_g": round(fat_g + d_fat, 1),
               "note": "Propagated from the weight error only; excludes the regression's own error."}
    return {
        "estimated_fat_g": round(fat_g, 1), "estimated_oil_g": round(oil_g, 1),
        "estimated_oil_ml": round(oil_g / density, 1),
        # backend diagnostic only (ratio of two independent predictions); the frontend does not display it
        "individual_yield_estimate_pct": round(oil_g / fat_g * 100.0, 2) if fat_g > 0 else None,
        "method": PREDICTION_METHOD, "prediction_method": PREDICTION_METHOD, "validated": False,
        "status": "OK", "reason": None, "diagnostic": None, "error_range": rng,
        "basis": "Regression on live weight fitted to five measured research chickens (experimental).",
        "model_status": "experimental" if (fat_m["approval_status"] != "approved" or oil_m["approval_status"] != "approved")
        else "approved",
        "experimental": experimental, "weight_source": weight_source, "weight_provenance": prov,
        "supported_weight_range_kg": supported, "density_g_ml": density,
        "training_sample_count": min(fat_m["sample_count"], oil_m["sample_count"]),
        "fat_model_version": fat_m.get("version"), "oil_model_version": oil_m.get("version"),
        "model_version": oil_m.get("version"), "metrics": None, "user_note": USER_NOTE,
    }


_RECORD_KEYS = ("status", "reason", "prediction_method", "model_status", "experimental", "weight_source",
                "weight_provenance", "fat_model_version", "oil_model_version", "density_g_ml",
                "training_sample_count", "supported_weight_range_kg", "user_note")


def record_of(estimate: dict | None, internal: bool = False) -> dict | None:
    """The provenance record saved with a prediction and returned to the app. ``internal`` additionally keeps the
    backend-only diagnostics (derived individual yield, why a result was withheld); neither is shown to farmers."""
    if not estimate or "status" not in estimate:
        return None
    rec = {k: estimate.get(k) for k in _RECORD_KEYS}
    if internal:
        rec["individual_yield_estimate_pct"] = estimate.get("individual_yield_estimate_pct")
        rec["diagnostic"] = estimate.get("diagnostic")
    return rec


def parse_record(text) -> dict | None:
    try:
        rec = json.loads(text) if text else None
    except (TypeError, ValueError):
        return None
    return rec if isinstance(rec, dict) else None


def public_record(record: dict | None) -> dict | None:
    if not record:
        return None
    return {k: v for k, v in record.items() if k not in ("individual_yield_estimate_pct", "diagnostic")}
