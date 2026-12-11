"""Reads a digital weighing-scale display from the WHOLE photo, once, for a submitted photo.

Why this exists: the health/observation request only sees a padded crop of each chicken, so a scale
display beside or under the bird was never in the picture the model was given. Here the model gets the
full photo (longest side 1280 px, enough for seven-segment digits) and only transcribes text: the
weight field, the price fields and any capacity label, exactly as shown. Everything else (which field is
the weight, unit conversion, price consistency, plausibility, association with a chicken) is decided
by deterministic code in services/scene_context.py. The model is never asked to calculate or to guess.

One request per photo, cached by content, rate-limited, never run on live frames, and a failure
returns None (the scan carries on with its existing estimate and manual entry).
"""
from __future__ import annotations

import hashlib
import io
import json
import logging
import threading
from collections import OrderedDict

from PIL import Image

from utils.rate_limit import RateLimiter

logger = logging.getLogger("poultry.scale")

MAX_SIDE = 1280
CACHE_SIZE = 32
_cache: "OrderedDict[str, dict | None]" = OrderedDict()
_lock = threading.Lock()
_limiter = RateLimiter(max_calls=20, window_seconds=60)

PROMPT = """You transcribe a weighing scale in a photo for a poultry farm app. Answer ONLY with JSON:
{"scale_visible": <true/false>,
 "display_type": "digital" | "analog" | "unknown",
 "weight_text": "<the digits of the WEIGHT reading exactly as displayed, with its decimal point, e.g. 1.695; null if not clearly readable>",
 "weight_unit": "kg" | "g" | "lb" | "oz" | null,
 "unit_price_text": "<digits of the UNIT PRICE field if the scale has one, else null>",
 "total_price_text": "<digits of the TOTAL PRICE field if the scale has one, else null>",
 "capacity_text": "<a printed maximum capacity such as 'Max 30 kg' if you see one, else null>",
 "needle_reading_text": "<analog dial only, see rules, else null>",
 "dial_unit": "kg" | "g" | "lb" | "oz" | null,
 "dial_max_text": "<analog dial only: the largest printed number, else null>",
 "needle_clear": <true/false, analog dial only>}
Rules:
- Many scales show three numbers: WEIGHT, UNIT PRICE and TOTAL PRICE. Use the field labelled weight (usually
  the one with the kg or g unit marker). Never put a price in weight_text.
- Copy digits exactly, keep the decimal point, never round, never add or complete a missing digit.
- If any digit of the weight is unclear, cut off, or hidden by glare, set weight_text to null.
- weight_unit is the unit the display or its label shows. If no unit is visible, null.
- For an analog dial with a needle set display_type "analog" and weight_text null, then fill the analog fields:
  needle_reading_text = the number on the dial's printed scale that the needle's POINTED TIP indicates (the
  end of the needle that reaches the numbers, never the short tail or counterweight on the other side of
  the pivot). If the tip is between two graduations, give the in-between value as the dial's own
  graduations allow, otherwise the nearest graduation. dial_unit = the unit printed on the dial. dial_max_text
  = the largest number printed on the dial (its capacity); this is NOT the reading unless the needle really
  points at it. needle_clear = true only if you can clearly see the needle tip and the numbers around it;
  otherwise false and needle_reading_text null. Never guess a reading from numbers merely printed nearby.
- If there is no weighing scale, scale_visible false and every other field null."""


def _text(value):
    if value is None:
        return None
    text = str(value).strip()
    return text[:16] if text and text.lower() not in ("null", "none", "n/a") else None


def parse(raw: str) -> dict | None:
    try:
        data = json.loads(raw.replace("```json", "").replace("```", "").strip())
    except (ValueError, AttributeError):
        return None
    if not isinstance(data, dict) or "scale_visible" not in data:
        return None
    kind = str(data.get("display_type") or "unknown").strip().lower()
    unit = str(data.get("weight_unit") or "").strip().lower() or None
    return {
        "scale_visible": bool(data.get("scale_visible")),
        "display_type": kind if kind in ("digital", "analog") else "unknown",
        "weight_text": _text(data.get("weight_text")),
        "weight_unit": unit,
        "unit_price_text": _text(data.get("unit_price_text")),
        "total_price_text": _text(data.get("total_price_text")),
        "capacity_text": _text(data.get("capacity_text")),
        "needle_reading_text": _text(data.get("needle_reading_text")),
        "dial_unit": str(data.get("dial_unit") or "").strip().lower() or None,
        "dial_max_text": _text(data.get("dial_max_text")),
        "needle_clear": bool(data.get("needle_clear")),
    }


def _shrink(image_bytes: bytes) -> bytes:
    image = Image.open(io.BytesIO(image_bytes))
    if max(image.size) > MAX_SIDE:
        image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.convert("RGB").save(out, format="JPEG", quality=88)
    return out.getvalue()


def read_scale(image_bytes: bytes) -> dict | None:
    """Raw transcription (see parse) or None when no provider could answer."""
    key = hashlib.sha256(image_bytes).hexdigest()
    with _lock:
        if key in _cache:
            _cache.move_to_end(key)
            return _cache[key]
    if not _limiter.allow("scale"):
        logger.warning("scale reading skipped: rate limit")
        return None
    try:
        from utils.chicken_verifier import _ask_models
        answer = _ask_models(_shrink(image_bytes), prompt=PROMPT, parse=parse)
    except Exception:  # noqa: BLE001
        logger.exception("scale reading failed")
        answer = None
    if answer is not None:
        with _lock:
            _cache[key] = answer
            while len(_cache) > CACHE_SIZE:
                _cache.popitem(last=False)
    return answer
