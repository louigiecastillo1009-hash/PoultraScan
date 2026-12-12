"""Locate a digital scale's LCD readout with plain OpenCV (no OCR, no model).

Backlit green LCD fields (weight / unit price / total price) are the brightest saturated-green rectangles in the
photo. The union of those fields is returned as the display region so (a) the display can be cropped and read at full
resolution for ground-truth extraction (Branch A) and (b) it can be blanked out of anything that feeds weight
PREDICTION (Branch B), keeping the target label out of the prediction inputs.

This only finds where a display probably is. It does not read it, and it returns None when nothing plausible is found.
"""
from __future__ import annotations

import cv2
import numpy as np

# Backlit green LCD in OpenCV HSV (H 0-179). Deliberately tight on saturation/value so foliage does not match.
_LO, _HI = np.array([35, 70, 140]), np.array([80, 255, 255])


def find_lcd_fields(image_bgr: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Boxes (x, y, w, h) of rectangular, solid, bright-green blobs, largest first."""
    h, w = image_bgr.shape[:2]
    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, _LO, _HI)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 5)))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < 0.00025 * w * h or area > 0.03 * w * h:           # LCD field: small share of the frame
            continue
        (cx, cy), (rw, rh), _ = cv2.minAreaRect(c)                  # fields are tilted in oblique photos
        if min(rw, rh) < 1 or area / (rw * rh) < 0.6 or not (1.2 <= max(rw, rh) / min(rw, rh) <= 8):
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        boxes.append((x, y, bw, bh, float(max(rw, rh))))      # 5th item: long side of the tilted field, pixels
    return sorted(boxes, key=lambda b: -b[2] * b[3])


def display_region(image_bgr: np.ndarray, pad: float = 0.35) -> dict | None:
    """Union box of the LCD fields (needs at least two: a lone green blob is not enough evidence)."""
    fields = find_lcd_fields(image_bgr)
    best = None
    for ref in fields:                                   # the readout is a group of similar-sized fields close together
        ra = ref[2] * ref[3]
        cx, cy, reach = ref[0] + ref[2] / 2, ref[1] + ref[3] / 2, 3.5 * max(ref[2], ref[3])
        group = [f for f in fields if 0.35 <= (f[2] * f[3]) / ra <= 2.8
                 and abs(f[0] + f[2] / 2 - cx) < reach and abs(f[1] + f[3] / 2 - cy) < reach]
        span = (max(f[0] + f[2] for f in group) - min(f[0] for f in group)) if group else 1e9
        if len(group) >= 2 and (best is None or (len(group), -span) > (len(best), -best_span)):
            best, best_span = group, span
    if best is None:
        return None
    near = best
    x0, y0 = min(f[0] for f in near), min(f[1] for f in near)
    x1, y1 = max(f[0] + f[2] for f in near), max(f[1] + f[3] for f in near)
    h, w = image_bgr.shape[:2]
    px, py = int((x1 - x0) * pad), int((y1 - y0) * pad)
    x0, y0, x1, y1 = max(0, x0 - px), max(0, y0 - py), min(w, x1 + px), min(h, y1 + py)
    return {"box": (x0, y0, x1 - x0, y1 - y0), "fields": len(near),
            # Long side of the LCD fields: a same-device ruler (physical size unknown, foreshortened by the view angle).
            "field_long_side_px": float(np.median([f[4] for f in near]))}


def crop_display(image_bgr: np.ndarray, region: dict, min_width: int = 900) -> np.ndarray:
    """The display crop, upscaled (cubic) so small seven-segment digits stay legible for the reader."""
    x, y, w, h = region["box"]
    crop = image_bgr[y:y + h, x:x + w]
    if crop.shape[1] < min_width:
        s = min_width / crop.shape[1]
        crop = cv2.resize(crop, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    return crop


def blank_display(image_bgr: np.ndarray, region: dict | None, extra_pad: float = 0.3) -> np.ndarray:
    """Copy of the image with the display region filled flat grey (no weight digits can reach a predictor)."""
    out = image_bgr.copy()
    if region:
        x, y, w, h = region["box"]
        px, py = int(w * extra_pad), int(h * extra_pad)
        out[max(0, y - py):y + h + py, max(0, x - px):x + w + px] = 128
    return out
