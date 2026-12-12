"""Authoritative weight source selection (one place, shared by every dependent calculation).

Priority (strict):
  0. weight the farmer typed themselves (an explicit override; never silently replaced)
  1. a reliably recognised weighing-scale reading  <- automatic, no confirmation required
  2. approved/calibrated regression value
  3. experimental feature-assisted AI estimate (clearly an estimate)
  4. nothing: a specific "better scan" reason, never a fabricated number

A scale reading is never averaged with, corrected by, or replaced by an AI value. Whether a reading is reliable is
decided here from the deterministic checks already stored with the screening (digits parsed, unit known, plausible
range, not a price/capacity field, price relationship, single chicken) plus the optional secondary-vision check.
"""
from __future__ import annotations

# Statuses produced by scene_context.interpret_scale_display that are never selectable.
_NOT_SELECTABLE = ("NOT_PRESENT", "NOT_LEGIBLE", "AMBIGUOUS", "IMPLAUSIBLE", "MULTIPLE_CHICKENS", "ANALOG_DETECTED")


def verified_scale(screening: dict | None) -> dict | None:
    """The scale reading to use automatically, or None. Returns {kg, display_type, approximate, price_check,
    dual_verified, verification}. Preserves the full precision the display reported (no rounding to 1 dp)."""
    block = (screening or {}).get("scale_reading") or {}
    kg = block.get("suggested_weight_kg")
    if block.get("status") != "SUGGESTED" or kg is None or block.get("dual_vision_conflict"):
        return None                       # unread / ambiguous / disputed by the independent second read: ask for a better photo
    if block.get("price_check") is False:
        return None                       # weight x unit price does not equal the shown total: do not guess which number is wrong
    dual = (screening or {}).get("dual_vision") or {}
    dual_verified = bool(dual.get("dual_verified")) and dual.get("status") == "AGREE"
    return {
        "kg": float(kg),
        "display_type": block.get("display_type", "digital"),
        "approximate": bool(block.get("approximate")),
        "price_check": block.get("price_check"),
        "dual_verified": dual_verified,          # never claimed when the second model failed or was not run
        "verification": ("price_and_dual" if dual_verified and block.get("price_check") else
                         "dual" if dual_verified else "price" if block.get("price_check") else "single_read"),
    }


def select_weight(measured_kg, scale: dict | None, calibrated_kg, ai_kg, ai_enabled: bool = True) -> dict:
    """Return {weight, source, method}. Pure function; every caller uses it so no component picks its own weight."""
    if measured_kg is not None:
        return {"weight": measured_kg, "source": "user", "method": "user_measured"}
    if scale is not None:
        return {"weight": scale["kg"], "source": "scale", "method": "scale_reading"}
    if calibrated_kg is not None:
        return {"weight": calibrated_kg, "source": "calibrated", "method": "calibrated_regression"}
    if ai_kg is not None and ai_enabled:
        return {"weight": ai_kg, "source": "ai", "method": "legacy_visual"}
    return {"weight": None, "source": None, "method": None}


def mark_scale_applied(screening: dict | None) -> None:
    """Record on the stored scale block what selection decided, so the saved scan and the UI agree with it."""
    block = (screening or {}).get("scale_reading")
    if not block or block.get("status") != "SUGGESTED":
        return
    if verified_scale(screening):
        block.update(requires_confirmation=False, applied=True,
                     note="Weight read from the scale dial; approximate." if block.get("approximate")
                     else "Weight read from the scale in the photo.")
    else:
        block.update(applied=False)
