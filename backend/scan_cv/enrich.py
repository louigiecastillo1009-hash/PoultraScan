"""Connects the optional measurement services to the scan pipeline.

Runs once per submitted photo, after instance segmentation. Every step is independently flag-gated and wrapped, so
a missing model or an error in an optional component leaves ordinary detection, health screening and any scale
reading untouched. Results are stored under ``detection["features"]`` and are facts for the weight pipeline, not
weights themselves.

Flags: GEOMETRIC_RECONSTRUCTION_ENABLED (default true: cheap arithmetic on the existing mask),
DEPTH_ESTIMATION_ENABLED (default false), ANATOMICAL_LANDMARKS_ENABLED (default false; no compatible model yet).
"""
from __future__ import annotations

import os

import cv2
import numpy as np

from . import depth, geometry, landmarks


def _flag(name: str, default: bool) -> bool:
    raw = os.getenv(name, "").strip().lower()
    return default if raw == "" else raw in ("1", "true", "yes", "on")


def contour_mask(seg: dict, width: int, height: int) -> np.ndarray | None:
    """Rasterise a segmentation's stored outline back to full image coordinates (None if unusable)."""
    pts = seg.get("contour_norm") if seg else None
    if not pts or len(pts) < 3:
        return None
    poly = np.array([[x * width, y * height] for x, y in pts], np.float32).round().astype(np.int32)
    mask = np.zeros((height, width), np.uint8)
    cv2.fillPoly(mask, [poly], 1)
    return mask.astype(bool)


def enrich_detections(image: np.ndarray, detections: list[dict], calibration: dict) -> dict:
    """Mutates ``detection["features"]``; returns a summary of which components ran (for diagnostics/benchmarks)."""
    h, w = image.shape[:2]
    summary = {"geometry": False, "depth": None, "landmarks": None}
    targets = [d for d in detections if d.get("segmentation", {}).get("reliable") and d.get("features") is not None]
    if not targets:
        return summary

    if _flag("GEOMETRIC_RECONSTRUCTION_ENABLED", True):
        for d in targets:
            d["features"]["geometry"] = geometry.view_features(d["segmentation"], calibration)
        summary["geometry"] = True

    if depth.enabled():
        try:
            dmap = depth.depth_map(image)               # ONE inference per photo, shared by every chicken in it
            for d in targets:
                mask = contour_mask(d["segmentation"], w, h)
                d["features"]["depth"] = depth.depth_features(dmap, mask) if mask is not None else \
                    {"available": False, "reason": "NO_MASK", "metric": False}
            summary["depth"] = "ok"
        except FileNotFoundError:
            summary["depth"] = "DEPTH_MODEL_MISSING"
        except Exception as exc:                        # optional component: never break the scan
            summary["depth"] = f"DEPTH_FAILED:{type(exc).__name__}"
        finally:
            dmap = None
            if not _flag("DEPTH_KEEP_LOADED", False):   # small server: give the model's memory back after each photo
                depth.release()

    if landmarks.enabled():
        res = landmarks.detect(image)
        summary["landmarks"] = res["reason"]
        for d in targets:
            d["features"]["landmarks"] = {"available": res["available"], "reason": res["reason"]}
    return summary
