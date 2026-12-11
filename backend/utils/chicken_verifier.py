"""On-demand "is there a chicken in this photo?" check with a vision model.

Used ONLY for a submitted photo whose on-device evidence is unclear (see scan_cv/recognition.py),
never for live camera frames. One lean request: a yes/no, a count and what else is there, with no
bounding boxes (so nothing is invented and the answer is cheap). Identical photos are answered once
(cache), calls are rate-limited, and any failure returns None so the caller can say "couldn't
confirm" rather than guess.

Providers: the same capability-aware chain the chicken counter already uses (Gemini free models,
paid models only when billing is on, then OpenRouter free vision models). Nothing new is added.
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

logger = logging.getLogger("poultry.verify")

MAX_SIDE = 768                      # enough to tell a chicken from a turkey; keeps input tokens low
_cache: "OrderedDict[str, dict | None]" = OrderedDict()
_cache_lock = threading.Lock()
CACHE_SIZE = 64
_limiter = RateLimiter(max_calls=30, window_seconds=60)   # per process; protects the free quota

PROMPT = """You check photos for a poultry farm app. Look at the photo and answer ONLY with JSON:
{"chicken_present": <true/false: is at least one real, live chicken (hen, rooster, chick) clearly visible>,
 "count": <integer number of live chickens you can see, 0 if none>,
 "other": "<what it shows instead if there is no chicken, e.g. duck, turkey, dog, person, drawing, eggs; else empty>",
 "clear_enough": <true/false: is the photo clear enough to be sure>}
Rules: ducks, geese, turkeys, guineafowl, pigeons, quail, toys, drawings, paintings, eggs, cooked or
plucked birds and photos of screens or paper are NOT live chickens. Count partly visible birds only
if you are sure they are chickens. If unsure, say chicken_present false and clear_enough false."""


def _shrink(image_bytes: bytes) -> bytes:
    image = Image.open(io.BytesIO(image_bytes))
    if max(image.size) > MAX_SIDE:
        image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.convert("RGB").save(out, format="JPEG", quality=80)
    return out.getvalue()


def _parse(text: str) -> dict | None:
    try:
        data = json.loads(text.replace("```json", "").replace("```", "").strip())
    except (ValueError, AttributeError):
        return None
    if not isinstance(data, dict) or "chicken_present" not in data:
        return None
    try:
        count = max(0, min(int(data.get("count") or 0), 500))
    except (TypeError, ValueError):
        count = 0
    present = bool(data["chicken_present"]) and (count > 0 or data.get("count") is None)
    if data.get("clear_enough") is False and not present:
        present = False
    return {"present": present, "count": count if present else 0, "other": str(data.get("other") or "")[:40],
            "clear_enough": data.get("clear_enough") is not False}


def _ask_models(image_bytes: bytes, prompt: str = PROMPT, parse=None) -> dict | None:
    """Try the existing provider chain; first usable answer wins. `prompt`/`parse` let other
    single-image questions (e.g. reading a scale display) reuse the same capability-aware chain."""
    parse = parse or _parse
    from google.genai import types

    from utils import gemini_image_counter as gc

    for model_name, tier in gc._build_model_chain():
        try:
            response = gc.client.models.generate_content(
                model=model_name,
                contents=[types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"), prompt],
            )
            parsed = parse(response.text)
            if parsed is not None:
                logger.info("chicken check answered by %s (%s tier)", model_name, tier)
                return parsed
        except Exception as exc:  # noqa: BLE001
            logger.warning("chicken check failed on %s: %s", model_name, type(exc).__name__)

    try:
        from utils.openrouter_vision import (OPENROUTER_API_KEY, OPENROUTER_VISION_MODELS, _image_to_data_url,
                                             client as router_client)
        if OPENROUTER_API_KEY:
            for model_name in OPENROUTER_VISION_MODELS:
                try:
                    response = router_client.chat.completions.create(
                        model=model_name, max_tokens=300,
                        messages=[{"role": "user", "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": _image_to_data_url(image_bytes)}}]}],
                    )
                    parsed = parse(response.choices[0].message.content)
                    if parsed is not None:
                        return parsed
                except Exception as exc:  # noqa: BLE001
                    logger.warning("chicken check failed on %s: %s", model_name, type(exc).__name__)
    except Exception:  # noqa: BLE001
        logger.exception("OpenRouter fallback unavailable for chicken check")
    return None


def verify_chicken(image_bytes: bytes) -> dict | None:
    """{present, count, other, clear_enough} or None when no provider could answer."""
    key = hashlib.sha256(image_bytes).hexdigest()
    with _cache_lock:
        if key in _cache:
            _cache.move_to_end(key)
            return _cache[key]
    if not _limiter.allow("verify"):
        logger.warning("chicken check skipped: rate limit")
        return None
    try:
        answer = _ask_models(_shrink(image_bytes))
    except Exception:  # noqa: BLE001
        logger.exception("chicken check failed")
        answer = None
    if answer is not None:                 # failures are not cached: the next try may succeed
        with _cache_lock:
            _cache[key] = answer
            while len(_cache) > CACHE_SIZE:
                _cache.popitem(last=False)
    return answer
