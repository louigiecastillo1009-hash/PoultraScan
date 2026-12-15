"""Experimental collected-fat and extractable-oil estimation from live weight (runtime, constant-time).

What this is: two SEPARATE linear regressions fitted offline (scripts/fit_fat_oil_models.py) to the researchers'
measured collected fat and extracted oil of five chickens. At scan time it is two multiplications and an addition.
What this is NOT: the camera does not observe internal fat. The weight comes from the existing authoritative weight
selection (services.weight_selection); this module never estimates weight, calls no AI provider and loads no model
framework or dataset. Oil is predicted DIRECTLY from weight (never fat x an average yield); volume = oil / the
research density. Nothing is clamped or extrapolated: out-of-range or physically inconsistent results are withheld.

Model selection (services.fat_oil_science holds the formulas and constants):
  * weight inside the OBSERVED research range (1.6-2.5 kg)  -> the linear models above (unchanged behaviour)
  * weight outside it, ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION=true, and inside the operational experimental range
    -> the EXPERIMENTAL allometric (power-law) models, always flagged extrapolated / not validated for that weight
  * otherwise "unavailable" with a specific reason. A negative or physically inconsistent result is never clamped,
    made absolute or replaced: it is withheld. The observed range is never silently redefined.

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
ALLO_FAT_FILE = os.path.join(MODEL_DIR, "fat", "allometric_fat_model.json")
ALLO_OIL_FILE = os.path.join(MODEL_DIR, "oil", "allometric_oil_model.json")
PREDICTION_METHOD = "research_regression"           # linear models inside the observed range (unchanged value)
ALLOMETRIC_METHOD = "allometric_regression"         # experimental, extrapolated
USER_NOTE = "Estimated from research data. Actual extraction results may vary."
EXTRAPOLATED_NOTE = ("Estimated beyond the current research weight range. "
                     "Experimental; not validated for this weight.")
_OK_STATUSES = ("experimental", "approved")
_MEASURED_METHODS = ("user_measured", "scale_reading")

_cache: dict = {}
_lock = threading.Lock()


def enabled() -> bool:
    return os.getenv("FAT_OIL_ESTIMATION_ENABLED", "true").strip().lower() in ("1", "true", "yes", "on")


def extrapolation_enabled() -> bool:
    """Default ON since the developer authorised it (2026-12-15). Set =false to roll back to the 1.6-2.5 kg research range.
    Still bounded by the experimental range (0.8-3.4 kg) and the physical-consistency gate; always labelled experimental."""
    return os.getenv("ENABLE_EXPERIMENTAL_FAT_OIL_EXTRAPOLATION", "true").strip().lower() in ("1", "true", "yes", "on")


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


def allometric_problems(model, task: str) -> list[str]:
    """Why an allometric artifact must NOT be used (empty = usable)."""
    if not isinstance(model, dict):
        return ["not a JSON object"]
    p = []
    if model.get("approval_status") not in _OK_STATUSES:
        p.append("approval_status must be 'experimental' or 'approved'")
    c = model.get("coefficients") or {}
    if not (_finite(c.get("a")) and c["a"] > 0):
        p.append("coefficients.a must be a positive finite number")
    if not _finite(c.get("b")):
        p.append("coefficients.b must be finite")
    obs = (model.get("supported_input_range") or {}).get("live_weight_kg")
    exp = model.get("experimental_calculation_range_kg")
    if not (isinstance(obs, list) and len(obs) == 2 and all(_finite(v) for v in obs) and 0 < obs[0] < obs[1]):
        p.append("supported_input_range.live_weight_kg must be [low, high] with 0 < low < high")
    if not (isinstance(exp, list) and len(exp) == 2 and all(_finite(v) for v in exp) and 0 < exp[0] < exp[1]):
        p.append("experimental_calculation_range_kg must be [low, high] with 0 < low < high")
    elif isinstance(obs, list) and len(obs) == 2 and not (exp[0] <= obs[0] and exp[1] >= obs[1]):
        p.append("experimental range must contain the observed range")
    if not isinstance(model.get("sample_count"), int) or model["sample_count"] < 1:
        p.append("sample_count missing")
    if task == "oil":
        d = model.get("research_density_g_per_ml")
        if not (_finite(d) and d > 0):
            p.append("research_density_g_per_ml must be a positive finite number")
    return p


def _read(path: str, task: str, check=None):
    try:
        with open(path, encoding="utf-8") as fh:
            model = json.load(fh)
    except OSError:
        return None, ["artifact file not found"]
    except ValueError:
        return None, ["artifact is not valid JSON"]
    problems = (check or artifact_problems)(model, task)
    return (None if problems else model), problems


def load_models(fat_path: str = FAT_FILE, oil_path: str = OIL_FILE, use_cache: bool = True,
                allo_fat_path: str = ALLO_FAT_FILE, allo_oil_path: str = ALLO_OIL_FILE) -> dict:
    """{'fat','oil': linear models, 'allo_fat','allo_oil': allometric models (each model|None), 'problems': {...}}.
    Cached after the first read. A missing/invalid allometric artifact only disables extrapolation."""
    key = (fat_path, oil_path, allo_fat_path, allo_oil_path)
    if use_cache and key in _cache:
        return _cache[key]
    with _lock:
        fat, fp = _read(fat_path, "fat")
        oil, op = _read(oil_path, "oil")
        afat, afp = _read(allo_fat_path, "fat", allometric_problems)
        aoil, aop = _read(allo_oil_path, "oil", allometric_problems)
        _cache[key] = loaded = {"fat": fat, "oil": oil, "allo_fat": afat, "allo_oil": aoil,
                                "problems": {"fat": fp, "oil": op, "allo_fat": afp, "allo_oil": aop}}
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


def experimental_range(afat: dict, aoil: dict) -> tuple[float, float]:
    """Operational range for the extrapolated estimate: the artifacts' range, optionally narrowed/widened by
    EXPERIMENTAL_FAT_OIL_MIN_KG / _MAX_KG. An override that would not contain the observed range is ignored."""
    lo = max(afat["experimental_calculation_range_kg"][0], aoil["experimental_calculation_range_kg"][0])
    hi = min(afat["experimental_calculation_range_kg"][1], aoil["experimental_calculation_range_kg"][1])
    try:
        elo = float(os.getenv("EXPERIMENTAL_FAT_OIL_MIN_KG", "") or lo)
        ehi = float(os.getenv("EXPERIMENTAL_FAT_OIL_MAX_KG", "") or hi)
    except ValueError:
        return lo, hi
    olo = max(afat["supported_input_range"]["live_weight_kg"][0], aoil["supported_input_range"]["live_weight_kg"][0])
    ohi = min(afat["supported_input_range"]["live_weight_kg"][1], aoil["supported_input_range"]["live_weight_kg"][1])
    return (elo, ehi) if (math.isfinite(elo) and math.isfinite(ehi) and 0 < elo <= olo and ehi >= ohi) else (lo, hi)


def _unavailable(status: str, reason: str, weight_source=None, detail=None, models=None, supported=None,
                 experimental=None, within=None) -> dict:
    return {
        "estimated_fat_g": None, "estimated_oil_g": None, "estimated_oil_ml": None,
        "individual_yield_estimate_pct": None, "method": "unavailable", "prediction_method": PREDICTION_METHOD,
        "validated": False, "status": status, "prediction_status": "unavailable", "reason": reason, "diagnostic": detail,
        "error_range": None, "basis": None, "model_status": None, "experimental": None,
        "weight_source": weight_source, "weight_provenance": weight_provenance(weight_source),
        "supported_weight_range_kg": supported, "observed_research_range_kg": supported,
        "experimental_range_kg": experimental,
        "regression_form": None, "is_extrapolated": False, "within_observed_research_range": within,
        "density_g_ml": None, "training_sample_count": None, "fat_model_version": None, "oil_model_version": None,
    }


def _predict(form: str, model: dict, w: float) -> float:
    if form == "allometric":
        return model["coefficients"]["a"] * w ** model["coefficients"]["b"]
    return model["intercept"] + model["coefficients"]["live_weight_kg"] * w


def _slope(form: str, model: dict, w: float) -> float:
    c = model["coefficients"]
    return c["a"] * c["b"] * w ** (c["b"] - 1) if form == "allometric" else c["live_weight_kg"]


def _finish(w, form, fat_m, oil_m, weight_error_kg, weight_source, supported, experimental, within) -> dict:
    """Shared computation + physical-consistency gate for BOTH regression forms. Nothing is clamped."""
    from services.fat_oil_science import individual_yield_pct, oil_volume_ml
    fat_g, oil_g = _predict(form, fat_m, w), _predict(form, oil_m, w)
    density = oil_m["research_density_g_per_ml"]
    problems = consistency_problems(w, fat_g, oil_g, density)
    if problems:
        out = _unavailable("INCONSISTENT", "OIL_INCONSISTENT", weight_source, "; ".join(problems), supported=supported,
                           experimental=experimental, within=within)
        out["regression_form"] = form
        return out
    prov = weight_provenance(weight_source)
    approved = fat_m["approval_status"] == "approved" and oil_m["approval_status"] == "approved"
    extrapolated = form == "allometric"
    rng = None
    if weight_error_kg is not None and _finite(weight_error_kg) and weight_error_kg >= 0:
        d_oil = abs(_slope(form, oil_m, w)) * weight_error_kg
        d_fat = abs(_slope(form, fat_m, w)) * weight_error_kg
        rng = {"low_g": max(0.0, oil_g - d_oil), "high_g": oil_g + d_oil,
               "fat_low_g": max(0.0, fat_g - d_fat), "fat_high_g": fat_g + d_fat,
               "note": "Propagated from the weight error only; excludes the regression's own error."}
    return {
        # FULL precision: rounding is a presentation concern (frontend formats 1 dp on the card, 2 dp in the details),
        # so values are never rounded twice. Stored DB columns are coarser; the record in fat_oil_estimate is exact.
        "estimated_fat_g": fat_g, "estimated_oil_g": oil_g,
        "estimated_oil_ml": oil_volume_ml(oil_g, density),
        # ratio of the two INDIVIDUAL predictions (never an average or fixed yield); shown only in research details
        "individual_yield_estimate_pct": individual_yield_pct(oil_g, fat_g) if fat_g > 0 else None,
        "estimated_oil_yield_pct": individual_yield_pct(oil_g, fat_g) if fat_g > 0 else None,
        "architecture": "direct_allometric" if extrapolated else "direct_linear",
        "method": ALLOMETRIC_METHOD if extrapolated else PREDICTION_METHOD,
        "prediction_method": ALLOMETRIC_METHOD if extrapolated else PREDICTION_METHOD,
        "regression_form": form, "validated": False, "status": "OK", "prediction_status": "available",
        "reason": None, "diagnostic": None, "error_range": rng,
        "basis": ("Experimental power-law (allometric) regression extrapolated beyond the five measured research chickens."
                  if extrapolated else "Regression on live weight fitted to five measured research chickens (experimental)."),
        "model_status": "approved" if approved else "experimental",
        "experimental": True if extrapolated else (not approved or prov == "experimental_predicted"),
        "is_extrapolated": extrapolated, "within_observed_research_range": within,
        "weight_source": weight_source, "weight_provenance": prov,
        "supported_weight_range_kg": supported, "observed_research_range_kg": supported,
        "experimental_range_kg": experimental,
        "density_g_ml": density, "training_sample_count": min(fat_m["sample_count"], oil_m["sample_count"]),
        "fat_model_version": fat_m.get("version"), "oil_model_version": oil_m.get("version"),
        "fat_model_id": fat_m.get("model_id"), "oil_model_id": oil_m.get("model_id"),
        "model_version": oil_m.get("version"), "metrics": None,
        "user_note": EXTRAPOLATED_NOTE if extrapolated else USER_NOTE,
    }


def estimate_fat_oil(weight_kg, weight_error_kg: float | None = None, weight_source: str | None = None,
                     models: dict | None = None) -> dict:
    """Public entry point. The RAW weight is truncated to one decimal (services.fat_oil_science.truncate_weight_kg,
    applied exactly once, here) and the regression runs on that processed weight. The raw weight is returned untouched
    next to it; nothing else (market readiness, weight accuracy, research data) sees the processed value."""
    from services.fat_oil_science import WEIGHT_PROCESSING_METHOD, truncate_weight_kg
    raw = parse_weight(weight_kg)
    fields = {"raw_weight_kg": raw, "processed_weight_kg": None, "display_weight_kg": None,
              "weight_processing_method": WEIGHT_PROCESSING_METHOD}
    if raw is None:
        return {**_estimate(None, weight_error_kg, weight_source, models), **fields}
    try:
        processed = float(truncate_weight_kg(raw))
    except ValueError as exc:
        return {**_unavailable("WEIGHT_UNAVAILABLE", "WEIGHT_UNAVAILABLE", weight_source, str(exc)), **fields}
    fields.update(processed_weight_kg=processed, display_weight_kg=processed)
    out = {**_estimate(processed, weight_error_kg, weight_source, models), **fields}
    # Truncation can move a chicken INTO the observed range (2.599 -> 2.5). The ORIGINAL weight is judged separately so
    # it is never presented as inside the research range when it is not.
    sr = out.get("supported_weight_range_kg")
    out["raw_within_observed_research_range"] = (sr["min"] <= raw <= sr["max"]) if sr else None
    return out


def _estimate(weight_kg, weight_error_kg: float | None = None, weight_source: str | None = None,
              models: dict | None = None) -> dict:
    """Model selection on the PROCESSED weight (see estimate_fat_oil).
    Collected-fat and extractable-oil estimate for a finalized live weight. Never raises, never fabricates.
    Selection: observed range -> linear; outside it -> allometric ONLY when extrapolation is explicitly enabled and the
    weight is inside the experimental range; otherwise unavailable with a specific reason."""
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
    if lo <= w <= hi:                                                          # Scenario A: observed research range
        return _finish(w, "linear", fat_m, oil_m, weight_error_kg, weight_source, supported, None, True)
    if not extrapolation_enabled():                                            # Scenario B off: the range guard stays
        return _unavailable("OUT_OF_SUPPORTED_RANGE", "OIL_OUT_OF_RANGE", weight_source,
                            f"{w} kg outside {lo}-{hi} kg", supported=supported, within=False)
    afat, aoil = m.get("allo_fat"), m.get("allo_oil")
    if afat is None or aoil is None:
        return _unavailable("EXTRAPOLATION_MODEL_UNAVAILABLE", "OIL_MODEL_UNAVAILABLE", weight_source,
                            json.dumps({k: v for k, v in m.get("problems", {}).items() if k.startswith("allo")}),
                            supported=supported, within=False)
    elo, ehi = experimental_range(afat, aoil)
    experimental = {"min": elo, "max": ehi}
    if not elo <= w <= ehi:                                                    # Scenario C: unsupported input
        return _unavailable("OUT_OF_EXPERIMENTAL_RANGE", "OIL_OUT_OF_EXPERIMENTAL_RANGE", weight_source,
                            f"{w} kg outside the experimental calculation range {elo}-{ehi} kg", supported=supported,
                            experimental=experimental, within=False)
    return _finish(w, "allometric", afat, aoil, weight_error_kg, weight_source, supported, experimental, False)


_RECORD_KEYS = ("raw_weight_kg", "processed_weight_kg", "display_weight_kg", "weight_processing_method",
                "estimated_fat_g", "estimated_oil_g", "estimated_oil_ml", "estimated_oil_yield_pct", "architecture",
                "status", "prediction_status", "reason", "prediction_method", "regression_form", "model_status",
                "experimental", "is_extrapolated", "within_observed_research_range", "raw_within_observed_research_range", "weight_source", "weight_provenance",
                "fat_model_version", "oil_model_version", "fat_model_id", "oil_model_id", "density_g_ml",
                "training_sample_count", "supported_weight_range_kg", "observed_research_range_kg",
                "experimental_range_kg", "user_note")


def record_of(estimate: dict | None, internal: bool = False) -> dict | None:
    """The provenance record saved with a prediction and returned to the app. It carries the derived individual yield
    (ratio of the two individual predictions; shown only in research details). ``internal`` additionally keeps the
    backend-only diagnostic explaining why a result was withheld; that is never shown to farmers."""
    if not estimate or "status" not in estimate:
        return None
    rec = {k: estimate.get(k) for k in _RECORD_KEYS}
    rec["individual_yield_estimate_pct"] = estimate.get("individual_yield_estimate_pct")
    if internal:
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
    return {k: v for k, v in record.items() if k != "diagnostic"}
