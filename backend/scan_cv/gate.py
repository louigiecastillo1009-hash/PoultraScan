"""On-device "is this a chicken?" second opinion for the box detector.

Why it exists: the box detector (chicken_counter.onnx) was trained on one class, so it answers "where
is the most chicken-like thing?" and happily boxes dogs, goats, people, ducks and egg trays with
high confidence (measured on a hand-labelled set: 66% of non-chicken photos got a box at the 0.5
production threshold). Its confidence cannot separate those from real birds, so thresholds alone
cannot fix recognition.

This module scores an image (or a crop) with a small public ImageNet classifier (MobileNetV2, 14 MB,
Apache-2.0, run with ONNX Runtime on one CPU thread) and returns the probability mass on the two
chicken classes, "hen" and "cock". It is a SUPPORTING signal: scene types it is blind to (dense flocks
seen from far away, birds behind cages) are decided by the box detector and, when the two disagree, by
the on-demand vision check. Nothing here draws boxes or measures anything.
"""
from __future__ import annotations

import logging
import os
import threading

import cv2
import numpy as np

logger = logging.getLogger("poultry.cv")

GATE_MODEL_PATH = os.getenv(
    "SCAN_GATE_MODEL",
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "chicken_gate.onnx"),
)
CHICKEN_CLASSES = (7, 8)          # ImageNet-1k: "cock", "hen"
_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
_STD = np.array([0.229, 0.224, 0.225], np.float32)

_session = None
_input_name = None
_load_failed = False
_lock = threading.Lock()


def available() -> bool:
    """True when the classifier can be used. A missing or broken file disables the gate quietly:
    recognition then falls back to the box detector alone (the previous behaviour)."""
    return _get_session() is not None


def _get_session():
    global _session, _input_name, _load_failed
    with _lock:
        if _session is None and not _load_failed:
            if not os.path.exists(GATE_MODEL_PATH):
                _load_failed = True
                logger.warning("chicken gate model missing at %s; recognition uses the detector only", GATE_MODEL_PATH)
                return None
            try:
                import onnxruntime as ort

                options = ort.SessionOptions()
                options.intra_op_num_threads = 1
                options.inter_op_num_threads = 1
                options.enable_cpu_mem_arena = False
                options.enable_mem_pattern = False
                options.log_severity_level = 3
                _session = ort.InferenceSession(GATE_MODEL_PATH, options, providers=["CPUExecutionProvider"])
                _input_name = _session.get_inputs()[0].name
            except Exception:  # noqa: BLE001
                _load_failed = True
                logger.exception("chicken gate failed to load; recognition uses the detector only")
        return _session


def _tensor(bgr: np.ndarray) -> np.ndarray:
    small = cv2.resize(bgr, (224, 224), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    return ((rgb - _MEAN) / _STD).transpose(2, 0, 1)[None]


def chicken_score(bgr: np.ndarray) -> float | None:
    """Probability (0-1) that the picture shows a chicken, or None when the gate is unavailable."""
    session = _get_session()
    if session is None or bgr is None or bgr.size == 0:
        return None
    try:
        with _lock:
            logits = session.run(None, {_input_name: _tensor(bgr)})[0][0]
    except Exception:  # noqa: BLE001
        logger.exception("chicken gate inference failed")
        return None
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()
    return float(sum(probs[i] for i in CHICKEN_CLASSES))


def best_crop_score(bgr: np.ndarray, boxes: list[dict], limit: int = 3) -> float | None:
    """Highest score over the crops of the most confident boxes (None if nothing could be scored)."""
    scores = []
    for b in boxes[:limit]:
        x1, y1, x2, y2 = int(b["x1"]), int(b["y1"]), int(b["x2"]), int(b["y2"])
        if x2 - x1 < 8 or y2 - y1 < 8:
            continue
        score = chicken_score(bgr[max(0, y1):y2, max(0, x1):x2])
        if score is not None:
            scores.append(score)
    return max(scores) if scores else None
