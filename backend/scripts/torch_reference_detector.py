"""DEV-ONLY reference: the previous PyTorch/Ultralytics detector, kept to compare against the ONNX one.
Not imported by the application. Needs requirements-dev.txt (torch + ultralytics)."""
from __future__ import annotations

import logging
import os
import threading
import time

import numpy as np

from scan_cv.config import ScanParams

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "chicken_counter.pt")

_model = None
_lock = threading.Lock()
logger = logging.getLogger("poultry.cv")


class DetectorUnavailable(RuntimeError):
    """Raised when the detection model cannot be loaded or run."""


def _get_model():
    global _model
    with _lock:
        if _model is None:
            if not os.path.exists(MODEL_PATH):
                raise DetectorUnavailable("Detection model file is missing.")
            try:
                from utils.runtime_info import snapshot
                before, started = snapshot(), time.perf_counter()
                from ultralytics import YOLO  # heavy import, deferred
                _model = YOLO(MODEL_PATH)
                after = snapshot()
                logger.info("detector loaded in %.1fs rss_mb %s -> %s (container limit %s MB)",
                            time.perf_counter() - started, before["rss_mb"], after["rss_mb"], after["memory_limit_mb"])
            except Exception as exc:  # noqa: BLE001
                raise DetectorUnavailable("Detection model failed to load.") from exc
        return _model


def detect(image: np.ndarray, params: ScanParams) -> list[dict]:
    """Return boxes in pixel coords: [{x1,y1,x2,y2,confidence}], best first."""
    model = _get_model()
    try:
        with _lock:  # ultralytics predictors are not thread-safe
            result = model.predict(
                image, imgsz=params.inference_size, conf=params.min_confidence,
                iou=params.nms_iou, max_det=params.max_detections, device="cpu", verbose=False,
            )[0]
    except Exception as exc:  # noqa: BLE001
        raise DetectorUnavailable("Detection failed.") from exc
    boxes = []
    for xyxy, conf in zip(result.boxes.xyxy.tolist(), result.boxes.conf.tolist()):
        x1, y1, x2, y2 = xyxy
        boxes.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "confidence": float(conf)})
    boxes.sort(key=lambda b: -b["confidence"])
    return boxes
