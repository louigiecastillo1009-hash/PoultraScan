"""Anatomical landmark interface (chicken-specific pose model).

STATUS: BLOCKED. No pretrained chicken/poultry keypoint model with known keypoint definitions, training data, licence
and accuracy evidence was found (public YOLO-pose weights are human-keypoint models and must not be used for birds).
This module therefore defines the validated result contract and a loader that only activates when an operator supplies
BOTH an ONNX file and a JSON sidecar describing its keypoints, species coverage, licence and dataset. Nothing here
invents coordinates; a missing/hidden landmark stays ``None`` and measurements that need it are refused.
"""
from __future__ import annotations

import json
import math
import os

REQUIRED_SIDECAR = ("species", "keypoints", "licence", "dataset")


def enabled() -> bool:
    return os.getenv("ANATOMICAL_LANDMARKS_ENABLED", "false").strip().lower() in ("1", "true", "yes", "on")


def model_status(path: str | None = None) -> dict:
    """Is a usable, documented model installed? Never raises."""
    path = path or os.getenv("LANDMARK_MODEL_PATH", "")
    if not path or not os.path.isfile(path):
        return {"available": False, "reason": "NO_COMPATIBLE_MODEL"}
    try:
        with open(path + ".json", "r", encoding="utf-8") as fh:
            meta = json.load(fh)
    except (OSError, ValueError):
        return {"available": False, "reason": "MODEL_METADATA_MISSING"}
    missing = [k for k in REQUIRED_SIDECAR if not meta.get(k)]
    if missing:
        return {"available": False, "reason": "MODEL_METADATA_INCOMPLETE", "missing": missing}
    if "chicken" not in str(meta["species"]).lower() and "poultry" not in str(meta["species"]).lower():
        return {"available": False, "reason": "MODEL_NOT_CHICKEN_SPECIFIC"}
    return {"available": True, "reason": None, "keypoints": list(meta["keypoints"]), "meta": meta}


def validate_landmarks(raw: dict, image_w: int, image_h: int, chicken_id: int, keypoint_names: list[str]) -> dict:
    """Normalise a detector's output. Out-of-image or non-finite points become invisible (None), never clamped."""
    points = {}
    for name in keypoint_names:
        p = (raw or {}).get(name) or {}
        x, y, score = p.get("x"), p.get("y"), p.get("score")
        ok = all(isinstance(v, (int, float)) and math.isfinite(v) for v in (x, y)) and 0 <= x < image_w and 0 <= y < image_h
        points[name] = {"x": float(x) if ok else None, "y": float(y) if ok else None,
                        "visible": bool(ok and p.get("visible", True)),
                        "detection_score": score if isinstance(score, (int, float)) and math.isfinite(score) else None}
    return {"chicken_id": chicken_id, "image_size": [image_w, image_h], "points": points,
            "note": "detection scores are model confidences, not measurement accuracy"}


def needs(landmarks: dict | None, required: list[str]) -> list[str]:
    """Names among ``required`` that are missing or not visible: any result means the dependent measurement is refused."""
    pts = (landmarks or {}).get("points", {})
    return [n for n in required if not (pts.get(n) or {}).get("visible")]


def detect(image_bgr, chicken_id: int = 0) -> dict:
    if not enabled():
        return {"available": False, "reason": "LANDMARKS_DISABLED", "landmarks": None}
    status = model_status()
    if not status["available"]:
        return {"available": False, "reason": status["reason"], "landmarks": None}
    return {"available": False, "reason": "INFERENCE_NOT_IMPLEMENTED_FOR_THIS_MODEL", "landmarks": None}
