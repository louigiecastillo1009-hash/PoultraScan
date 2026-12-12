"""Relative depth (Depth Anything V2 Small, ONNX) as OPTIONAL extra geometry evidence.

Depth Anything V2 returns affine-invariant RELATIVE inverse depth ("larger = nearer", arbitrary scale and offset). It
is not metric: nothing here converts it to centimetres, distance, thickness or volume. Features are normalised within
each image so they only describe shape relative to that photo.

Safety: disabled unless DEPTH_ESTIMATION_ENABLED=true; the model is loaded lazily on first use, runs on CPU with a
bounded thread count, one inference at a time, and ANY failure returns an "unavailable" result instead of raising,
so scanning never depends on this component.
Model: onnx-community/depth-anything-v2-small (Apache-2.0), see models/depth/PROVENANCE.md.
"""
from __future__ import annotations

import os
import threading

import cv2
import numpy as np

MODEL_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "depth", "depth_anything_v2_small_int8.onnx")
_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
_STD = np.array([0.229, 0.224, 0.225], np.float32)
_lock = threading.Lock()          # one inference at a time: bounded memory on a small server
_state: dict = {"session": None, "path": None, "failed": None}


def enabled() -> bool:
    return os.getenv("DEPTH_ESTIMATION_ENABLED", "false").strip().lower() in ("1", "true", "yes", "on")


def input_size() -> int:
    """Longest-side inference size, a multiple of 14 (the ViT patch size). Smaller = less memory and time."""
    try:
        size = int(os.getenv("DEPTH_INPUT_SIZE", "252"))
    except ValueError:
        size = 252
    return max(14 * 8, min(14 * 37, size // 14 * 14))


def _unavailable(reason: str) -> dict:
    return {"available": False, "reason": reason, "metric": False, "features": None}


def _session(path: str = MODEL_FILE):
    if _state["session"] is not None and _state["path"] == path:
        return _state["session"]
    if not os.path.isfile(path):
        raise FileNotFoundError("DEPTH_MODEL_MISSING")
    import onnxruntime as ort
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = max(1, int(os.getenv("DEPTH_THREADS", "1")))
    opts.inter_op_num_threads = 1
    opts.enable_mem_pattern = False       # keeps peak memory lower for a single occasional session
    _state.update(session=ort.InferenceSession(path, opts, providers=["CPUExecutionProvider"]), path=path)
    return _state["session"]


def release() -> None:
    """Drop the session (frees the model's memory)."""
    _state.update(session=None, path=None)


def depth_map(image_bgr: np.ndarray, path: str = MODEL_FILE, size: int | None = None) -> np.ndarray:
    """Relative depth at the ORIGINAL image resolution, float32 in 0..1 (1 = nearest to the camera, per image)."""
    size = size or input_size()
    h, w = image_bgr.shape[:2]
    scale = size / max(h, w)
    nh, nw = max(14, round(h * scale / 14) * 14), max(14, round(w * scale / 14) * 14)
    rgb = cv2.cvtColor(cv2.resize(image_bgr, (nw, nh), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
    x = ((rgb.astype(np.float32) / 255.0 - _MEAN) / _STD).transpose(2, 0, 1)[None]
    with _lock:
        out = _session(path).run(None, {"pixel_values": np.ascontiguousarray(x)})[0]
    d = np.asarray(out, np.float32).reshape(out.shape[-2], out.shape[-1])
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)       # back to original coordinates
    lo, hi = np.percentile(d, [1, 99])
    if not np.isfinite(lo) or not np.isfinite(hi) or hi - lo < 1e-6:
        raise ValueError("DEPTH_FLAT")
    return np.clip((d - lo) / (hi - lo), 0, 1).astype(np.float32)


def depth_features(depth: np.ndarray, mask: np.ndarray, min_pixels: int = 400) -> dict:
    """Relative features of the masked chicken. Unitless; ``mask`` is a boolean array of the depth map's size."""
    mask = mask.astype(bool)
    if mask.shape != depth.shape:
        return _unavailable("MASK_SHAPE_MISMATCH")
    inside = depth[mask]
    inside = inside[np.isfinite(inside)]
    ring = cv2.dilate(mask.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~mask
    outside = depth[ring]
    if inside.size < min_pixels or outside.size < min_pixels // 4:
        return _unavailable("MASK_TOO_SMALL_FOR_DEPTH")
    gy, gx = np.gradient(depth)
    grad = np.hypot(gx, gy)[mask]
    ys, xs = np.nonzero(mask)
    # Depth change along the body's long axis (head-to-tail trend) and its curvature around the median.
    pts = np.stack([xs, ys], 1).astype(np.float32)
    _, vecs = cv2.PCACompute(pts, mean=None)
    along = (pts - pts.mean(0)) @ vecs[0]
    slope = float(np.polyfit(along / (np.ptp(along) or 1.0), depth[mask], 1)[0]) if inside.size > 3 else None
    p10, p50, p90 = np.percentile(inside, [10, 50, 90])
    return {
        "available": True, "reason": None, "metric": False, "units": "relative_inverse_depth_per_image",
        "median_relative_depth": round(float(p50), 4),
        "relative_depth_spread": round(float(p90 - p10), 4),
        "relative_depth_std": round(float(inside.std()), 4),
        "foreground_background_separation": round(float(p50 - np.median(outside)), 4),
        "mean_gradient": round(float(grad.mean()), 5),
        "axial_trend": None if slope is None else round(slope, 4),
        "mask_pixels": int(inside.size),
        "limitations": ["relative_not_metric", "not_thickness_not_volume", "per_image_normalised"],
    }


def estimate(image_bgr: np.ndarray, mask: np.ndarray | None) -> dict:
    """Feature-flagged entry point. Never raises; returns an unavailable result with a reason instead."""
    if not enabled():
        return _unavailable("DEPTH_DISABLED")
    if mask is None:
        return _unavailable("NO_MASK")
    try:
        d = depth_map(image_bgr)
        return depth_features(d, mask)
    except FileNotFoundError:
        return _unavailable("DEPTH_MODEL_MISSING")
    except Exception as exc:                      # optional component: degrade, never break scanning
        _state["failed"] = type(exc).__name__
        return _unavailable("DEPTH_FAILED")
