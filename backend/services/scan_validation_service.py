"""Backend-authoritative scan validation. The client's own checks are advisory;
this service is the one that gates analysis and persistence."""
from __future__ import annotations

import io
import logging

from fastapi import HTTPException, status
from PIL import Image, ImageOps, UnidentifiedImageError

from scan_cv.detector import DetectorUnavailable
from scan_cv.pipeline import SINGLE, MULTIPLE, analyze

logger = logging.getLogger(__name__)

VALID_MODES = (SINGLE, MULTIPLE)
MAX_BYTES = 10 * 1024 * 1024
MAX_SIDE = 1920  # enough for detection + marker; bounds CPU cost
from utils.image_converter import MAX_PIXELS, ImageDimensionsError, open_bounded  # noqa: E402  one shared decoded-pixel budget


def _vision_check(image_bytes: bytes):
    from utils.chicken_verifier import verify_chicken
    return verify_chicken(image_bytes)


def _object_check(image_bytes: bytes, prompt: str, parse):
    """Per-candidate chicken verification through the existing vision provider chain (see utils.chicken_verifier).
    None means "could not verify" (timeout, rate limit, outage, unusable answer), never "not a chicken"."""
    from utils.chicken_verifier import ask_objects
    return ask_objects(image_bytes, prompt, parse)


def secondary_localizer():
    """(localizer, mode) for the secondary-vision recovery stage, or (None, "off") when it is disabled or not configured.
    Read at call time so the flag can be switched without a code change; SECONDARY_VISION_ENABLED=false (the default) means the
    original pipeline runs exactly as before."""
    from scan_cv import secondary_vision
    cfg = secondary_vision.load_config()
    if not cfg.configured:
        return None, "off"
    from scan_cv.config import load_params
    # Parse generously: the per-scan cap (secondary_max_candidates) is applied by the recovery stage to NEW proposals only, so
    # repeats of already-accepted chickens cannot use up its slots.
    return (lambda image, known: secondary_vision.localize(image, known, cfg, max_candidates=secondary_vision.PARSE_LIMIT)), cfg.mode


def secondary_skip_reason() -> str:
    """Why secondary_localizer() returned no localizer, as a short code for the scan audit (never a key or a message body)."""
    from scan_cv import secondary_vision
    cfg = secondary_vision.load_config()
    if not cfg.enabled:
        return "disabled"
    if cfg.mode == "off":
        return "mode_off"
    if not cfg.api_key:
        return "missing_key"
    if not cfg.model:
        return "missing_model"
    if cfg.provider not in ("openrouter", "gemini"):
        return "unsupported_provider"
    return "not_configured"


def _count_check(image_bytes: bytes) -> dict:
    """Distinct-chicken count from the existing vision chain plus the dedicated independent verifier.
    Only called for an AMBIGUOUS count on a final photo; failures simply leave the count uncertain."""
    from ai import chicken_count
    try:
        first = _vision_check(image_bytes)
    except Exception:  # noqa: BLE001
        first = None
    primary = first.get("count") if isinstance(first, dict) and first.get("present") is not None else None
    if isinstance(first, dict) and first.get("present") is False:
        primary = 0
    return chicken_count.combine(primary, chicken_count.ask_secondary(image_bytes))


def normalise_mode(mode: str | None) -> str:
    mode = (mode or MULTIPLE).lower()
    if mode not in VALID_MODES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unknown scan mode.")
    return mode


def prepare_image(contents: bytes) -> bytes:
    """Validate, apply EXIF rotation and bound the size. Returns JPEG bytes."""
    if not contents:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Uploaded image file is empty.")
    if len(contents) > MAX_BYTES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Image is too large (10 MB max).")
    try:
        image = open_bounded(contents, MAX_SIDE)           # pixel budget from the header, JPEG decoded at reduced scale
        # In place, no redundant full-size copies: each copy of a 12 MP photo is ~36 MB of RAM.
        ImageOps.exif_transpose(image, in_place=True)
        if image.mode != "RGB":
            image = image.convert("RGB")
    except HTTPException:
        raise
    except (ImageDimensionsError, Image.DecompressionBombError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Image dimensions are too large.")
    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unsupported or corrupted image file.")
    if max(image.size) > MAX_SIDE:
        image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.save(out, format="JPEG", quality=92)
    return out.getvalue()


def validate_image(contents: bytes, mode: str | None, final: bool = False) -> dict:
    """`final` = a photo being submitted (upload or captured frame): it also gets the recognition
    check (on-device classifier, then the vision model only if that is unclear). Live frames never do."""
    mode = normalise_mode(mode)
    jpeg = prepare_image(contents)
    localizer, secondary_mode = secondary_localizer() if final else (None, "off")
    try:
        return analyze(jpeg, mode, verifier=_vision_check if final else None, count_checker=_count_check if final else None,
                       object_verifier=_object_check if final else None, secondary_localizer=localizer, secondary_mode=secondary_mode,
                       secondary_skip_reason=None if localizer or not final else secondary_skip_reason())
    except DetectorUnavailable:
        logger.exception("Chicken detector unavailable")
        # Never silently bypass validation when a dependency fails.
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Chicken validation is temporarily unavailable. Please try again shortly.",
        )
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unsupported or corrupted image file.")
    except HTTPException:
        raise
    except MemoryError:
        logger.error("validation ran out of memory")
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            "Chicken validation is temporarily unavailable. Please try again shortly.")
    except Exception:  # noqa: BLE001 - structured failure instead of a bare 500
        logger.exception("Unexpected validation failure")
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            "Chicken validation is temporarily unavailable. Please try again shortly.")


def rejection_message(result: dict) -> str | None:
    """None when accepted; otherwise a user-facing reason."""
    if result["accepted"]:
        return None
    return result["guidance"]["message"]
