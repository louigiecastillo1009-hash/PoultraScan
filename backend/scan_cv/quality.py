"""Deterministic image-quality metrics (sharpness, exposure)."""
from __future__ import annotations

import cv2
import numpy as np

from .config import ScanParams

_ANALYSIS_WIDTH = 640


def decode_image(image_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Unreadable image")
    return image


def measure_quality(image: np.ndarray, params: ScanParams) -> dict:
    h, w = image.shape[:2]
    scale = _ANALYSIS_WIDTH / float(w) if w > _ANALYSIS_WIDTH else 1.0
    small = cv2.resize(image, (int(w * scale), int(h * scale))) if scale != 1.0 else image
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(gray.mean())
    issues = []
    if sharpness < params.min_sharpness:
        issues.append("BLURRY")
    if brightness < params.min_brightness:
        issues.append("TOO_DARK")
    elif brightness > params.max_brightness:
        issues.append("TOO_BRIGHT")
    return {
        "sharpness": round(sharpness, 1),
        "brightness": round(brightness, 1),
        "issues": issues,
        "ok": not issues,
    }
