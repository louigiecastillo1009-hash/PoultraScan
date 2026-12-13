"""Chicken Region-of-Interest service (pure NumPy/OpenCV, no model, no network).

One verified target chicken -> three SEPARATE branches that must never be mixed up:

  A  original photograph          scale recognition, marker calibration, chicken counting, plane geometry
  B  normalised chicken-only ROI  appearance models (vision observer, verifier, landmarks, shape regression)
  C  original geometry            bbox / mask / crop offsets / resize factor / padding, in ORIGINAL pixel units,
                                  so everything measured on B maps back onto A exactly

Cropping and resizing do NOT establish physical size: B deliberately carries no centimetre or distance claim.
Aspect ratio is always preserved (uniform scale + letterbox padding); the mask is warped with the same transform
(nearest neighbour) so it stays aligned with the pixels. The service accepts no weight, label, filename or scale
reading: there is nothing to leak into an independent prediction input (see ``assert_independent``).
"""
from __future__ import annotations

import cv2
import numpy as np

DEFAULT_PAD = 0.10          # same margin the existing observer crop uses (utils.image_cropper.CROP_PADDING_RATIO)
NEUTRAL_GREY = 128
_FORBIDDEN_KEYS = ("weight", "label", "actual", "kg", "truth", "filename", "scale_reading", "display")


class InvalidROI(ValueError):
    """The box/mask cannot produce a usable crop. Never silently replaced by the whole photograph."""


def _box_xyxy(box: dict, anchor: str) -> tuple[float, float, float, float]:
    """{x1,y1,x2,y2} is unambiguous. {x,y,width,height} needs ``anchor``: "topleft" (scan_cv detections:
    bounding_box.x/y are the top-left corner) or "center" (stored boxes used by utils.image_cropper)."""
    if all(k in box for k in ("x1", "y1", "x2", "y2")):
        return float(box["x1"]), float(box["y1"]), float(box["x2"]), float(box["y2"])
    if all(k in box for k in ("x", "y", "width", "height")):
        x, y, bw, bh = (float(box[k]) for k in ("x", "y", "width", "height"))
        if anchor == "center":
            return x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2
        if anchor == "topleft":
            return x, y, x + bw, y + bh
        raise InvalidROI("anchor must be 'topleft' or 'center'")
    raise InvalidROI("box needs x/y/width/height or x1/y1/x2/y2")


def mask_bbox(mask: np.ndarray) -> tuple[int, int, int, int] | None:
    ys, xs = np.nonzero(mask)
    if xs.size == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def extract_roi(image: np.ndarray, box: dict | None = None, mask: np.ndarray | None = None, *,
                padding: float = DEFAULT_PAD, out_size: int | None = 384, chicken_only: bool = True,
                anchor: str = "topleft") -> dict:
    """Build branches B and C for one chicken. ``mask`` (bool, full-image size) is optional but preferred.

    chicken_only=True greys everything outside the mask (other birds, scale display, litter) so an appearance model
    sees one bird; it needs a mask, otherwise the plain padded crop is returned and ``background_removed`` is False.
    """
    if image is None or image.ndim != 3:
        raise InvalidROI("image must be an HxWx3 array")
    h, w = image.shape[:2]
    if mask is not None:
        if mask.shape[:2] != (h, w):
            raise InvalidROI("mask is not aligned with the image")
        mask = mask.astype(bool)
    if box is not None:
        x0, y0, x1, y1 = _box_xyxy(box, anchor)
    elif mask is not None and mask_bbox(mask):
        x0, y0, x1, y1 = map(float, mask_bbox(mask))
    else:
        raise InvalidROI("need a box or a non-empty mask")
    if not np.isfinite([x0, y0, x1, y1]).all() or x1 <= x0 or y1 <= y0:
        raise InvalidROI("degenerate box")
    pad_x, pad_y = (x1 - x0) * padding, (y1 - y0) * padding
    cx0, cy0 = max(0, int(np.floor(x0 - pad_x))), max(0, int(np.floor(y0 - pad_y)))
    cx1, cy1 = min(w, int(np.ceil(x1 + pad_x))), min(h, int(np.ceil(y1 + pad_y)))
    if cx1 - cx0 < 8 or cy1 - cy0 < 8:
        raise InvalidROI("crop is smaller than 8 px")

    crop = image[cy0:cy1, cx0:cx1].copy()
    cmask = mask[cy0:cy1, cx0:cx1].copy() if mask is not None else None
    removed = False
    if chicken_only and cmask is not None and cmask.any():
        crop[~cmask] = NEUTRAL_GREY
        removed = True
    ch, cw = crop.shape[:2]

    scale, pad_l, pad_t, out_w, out_h = 1.0, 0, 0, cw, ch
    roi, roi_mask = crop, cmask
    if out_size:
        scale = out_size / max(cw, ch)                         # uniform: aspect ratio preserved
        nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
        interp = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
        resized = cv2.resize(crop, (nw, nh), interpolation=interp)
        pad_l, pad_t = (out_size - nw) // 2, (out_size - nh) // 2
        roi = np.full((out_size, out_size, 3), NEUTRAL_GREY, dtype=image.dtype)
        roi[pad_t:pad_t + nh, pad_l:pad_l + nw] = resized
        out_w = out_h = out_size
        if cmask is not None:
            rm = cv2.resize(cmask.astype(np.uint8), (nw, nh), interpolation=cv2.INTER_NEAREST).astype(bool)
            roi_mask = np.zeros((out_size, out_size), bool)
            roi_mask[pad_t:pad_t + nh, pad_l:pad_l + nw] = rm
    geometry = {                                               # branch C: ORIGINAL pixel units
        "original_size": [w, h],
        "bbox_original": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
        "crop_box_original": [cx0, cy0, cx1, cy1],
        "padding_ratio": padding, "padding_px": [round(pad_x, 1), round(pad_y, 1)],
        "resize_factor": scale, "letterbox_offset": [pad_l, pad_t], "roi_size": [out_w, out_h],
        "mask_area_px_original": int(mask.sum()) if mask is not None else None,
    }
    return {"roi": roi, "roi_mask": roi_mask, "geometry": geometry, "background_removed": removed,
            "has_mask": mask is not None,
            "note": "Normalised for appearance only. Pixel size here is NOT physical size."}


def roi_to_original(points, geometry: dict) -> np.ndarray:
    """Map (x, y) points from ROI pixels back to ORIGINAL photo pixels (inverse of crop + resize + letterbox)."""
    p = np.asarray(points, float).reshape(-1, 2)
    x = (p[:, 0] - geometry["letterbox_offset"][0]) / geometry["resize_factor"] + geometry["crop_box_original"][0]
    y = (p[:, 1] - geometry["letterbox_offset"][1]) / geometry["resize_factor"] + geometry["crop_box_original"][1]
    return np.stack([x, y], axis=1)


def original_to_roi(points, geometry: dict) -> np.ndarray:
    p = np.asarray(points, float).reshape(-1, 2)
    x = (p[:, 0] - geometry["crop_box_original"][0]) * geometry["resize_factor"] + geometry["letterbox_offset"][0]
    y = (p[:, 1] - geometry["crop_box_original"][1]) * geometry["resize_factor"] + geometry["letterbox_offset"][1]
    return np.stack([x, y], axis=1)


def assert_independent(meta: dict) -> None:
    """Raise if any key that could carry a known weight/label/scale text reaches an independent prediction input."""
    bad = [k for k in meta if any(f in str(k).lower() for f in _FORBIDDEN_KEYS)]
    if bad:
        raise AssertionError(f"ground-truth-like keys must not enter prediction inputs: {bad}")


def branches(image: np.ndarray, detection: dict, mask: np.ndarray | None, calibration: dict | None = None, *,
             out_size: int | None = 384) -> dict:
    """The three branches for one verified chicken. A is the untouched original (by reference, no copy)."""
    box = detection.get("bounding_box")             # scan_cv detections: top-left origin
    b = extract_roi(image, box, mask, out_size=out_size, anchor="topleft")
    return {
        "A_original": {"image": image, "calibration": calibration or {"available": False},
                       "uses": ["scale_recognition", "marker_calibration", "chicken_counting", "plane_geometry"]},
        "B_roi": {"image": b["roi"], "mask": b["roi_mask"], "background_removed": b["background_removed"],
                  "uses": ["vision_observer", "verifier", "landmarks", "shape_regression"], "note": b["note"]},
        "C_geometry": b["geometry"],
    }


def from_stored(image: np.ndarray, box_center: dict, segmentation: dict | None, *, out_size: int | None = 384,
                padding: float = DEFAULT_PAD) -> dict:
    """Build the ROI from what is ALREADY stored for a verified chicken: its centre-format box (the convention of
    utils.image_cropper / the saved detection) and its stored outline ``contour_norm``. No detector, segmenter or
    second inference runs: the original detection stays the single source of truth for the target chicken."""
    from .enrich import contour_mask
    h, w = image.shape[:2]
    mask = contour_mask(segmentation or {}, w, h)
    return extract_roi(image, box_center, mask, out_size=out_size, padding=padding, anchor="center")
