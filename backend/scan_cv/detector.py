"""Shared, lazily loaded chicken detector: ONNX Runtime on CPU. One session per process.

Replaces the PyTorch/Ultralytics inference path (about 330 MB of RAM) so the app fits a small
instance. The weights are the same trained model, exported with scripts/export_onnx.py.
Nothing here imports torch or ultralytics.

Pre/post-processing mirrors Ultralytics' detect pipeline for this single-class model:
letterbox to the model size (grey 114 padding), BGR->RGB, /255, then confidence filter, NMS at the
configured IoU, and boxes mapped back to the original pixel space.
"""
from __future__ import annotations

import logging
import os
import threading
import time

import cv2
import numpy as np

from .config import ScanParams

MODEL_PATH = os.getenv(
    "SCAN_DETECTOR_MODEL",
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "chicken_counter.onnx"),
)
PAD_VALUE = 114

_session = None
_input_name = None
_input_size = 640
_lock = threading.Lock()
logger = logging.getLogger("poultry.cv")


class DetectorUnavailable(RuntimeError):
    """Raised when the detection model cannot be loaded or run."""


def _threads() -> int:
    try:
        return max(1, int(os.getenv("SCAN_ONNX_THREADS", "1")))
    except ValueError:
        return 1


def _get_model():
    """Returns the ONNX session, creating it once (thread-safe)."""
    global _session, _input_name, _input_size
    with _lock:
        if _session is None:
            if not os.path.exists(MODEL_PATH):
                raise DetectorUnavailable("Detection model file is missing.")
            try:
                from utils.runtime_info import snapshot
                before, started = snapshot(), time.perf_counter()
                import onnxruntime as ort

                options = ort.SessionOptions()
                options.intra_op_num_threads = _threads()   # a 0.5 CPU instance gains nothing from more
                options.inter_op_num_threads = 1
                options.enable_cpu_mem_arena = False        # return buffers instead of hoarding them
                options.enable_mem_pattern = False
                options.log_severity_level = 3
                session = ort.InferenceSession(MODEL_PATH, options, providers=["CPUExecutionProvider"])
                shape = session.get_inputs()[0].shape
                _input_size = int(shape[2]) if isinstance(shape[2], int) else 640
                _input_name = session.get_inputs()[0].name
                _session = session
                after = snapshot()
                logger.info("detector loaded in %.1fs rss_mb %s -> %s (container limit %s MB)",
                            time.perf_counter() - started, before["rss_mb"], after["rss_mb"],
                            after["memory_limit_mb"])
            except DetectorUnavailable:
                raise
            except Exception as exc:  # noqa: BLE001
                raise DetectorUnavailable("Detection model failed to load.") from exc
        return _session


def letterbox(image: np.ndarray, size: int) -> tuple[np.ndarray, float, float, float]:
    """Resize keeping aspect ratio, pad to size x size. Returns (img, scale, pad_x, pad_y)."""
    h, w = image.shape[:2]
    scale = min(size / h, size / w)
    new_w, new_h = round(w * scale), round(h * scale)
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR) if (new_w, new_h) != (w, h) else image
    pad_x, pad_y = (size - new_w) / 2, (size - new_h) / 2
    top, bottom = round(pad_y - 0.1), round(pad_y + 0.1)
    left, right = round(pad_x - 0.1), round(pad_x + 0.1)
    out = cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_CONSTANT,
                             value=(PAD_VALUE, PAD_VALUE, PAD_VALUE))
    return out, scale, float(left), float(top)


def preprocess(image: np.ndarray, size: int) -> tuple[np.ndarray, float, float, float]:
    boxed, scale, pad_x, pad_y = letterbox(image, size)
    tensor = boxed[:, :, ::-1].transpose(2, 0, 1)                      # BGR -> RGB, HWC -> CHW
    tensor = np.ascontiguousarray(tensor, dtype=np.float32)[None] / 255.0
    return tensor, scale, pad_x, pad_y


def filter_false_positives(boxes: list[dict], width: int, height: int, params: ScanParams) -> list[dict]:
    """Drop boxes that cannot be a whole chicken. `boxes` must be sorted best-first."""
    min_side = params.min_box_side_fraction * min(width, height)
    kept: list[dict] = []
    for b in boxes:
        w, h = b["x2"] - b["x1"], b["y2"] - b["y1"]
        if w < min_side or h < min_side:
            continue
        if not (params.min_aspect <= w / h <= params.max_aspect):
            continue
        area = w * h
        nested = False
        for k in kept:
            iw = min(b["x2"], k["x2"]) - max(b["x1"], k["x1"])
            ih = min(b["y2"], k["y2"]) - max(b["y1"], k["y1"])
            if iw > 0 and ih > 0 and (iw * ih) / area >= params.containment_suppress:
                nested = True   # a part of an already accepted, more confident bird
                break
        if not nested:
            kept.append(b)
    return kept


def postprocess(output: np.ndarray, scale: float, pad_x: float, pad_y: float, width: int, height: int,
                params: ScanParams) -> list[dict]:
    """output: (1, 5, N) = cx, cy, w, h, score in letterboxed pixels."""
    pred = output[0].T                                                  # (N, 5)
    keep = pred[:, 4] >= params.min_confidence
    pred = pred[keep]
    if pred.shape[0] == 0:
        return []
    cx, cy, w, h, score = pred[:, 0], pred[:, 1], pred[:, 2], pred[:, 3], pred[:, 4]
    x1 = (cx - w / 2 - pad_x) / scale
    y1 = (cy - h / 2 - pad_y) / scale
    x2 = (cx + w / 2 - pad_x) / scale
    y2 = (cy + h / 2 - pad_y) / scale
    x1, x2 = np.clip(x1, 0, width), np.clip(x2, 0, width)
    y1, y2 = np.clip(y1, 0, height), np.clip(y2, 0, height)
    rects = np.stack([x1, y1, x2 - x1, y2 - y1], axis=1).astype(np.float32)
    idx = cv2.dnn.NMSBoxes(rects.tolist(), score.astype(np.float32).tolist(),
                           float(params.min_confidence), float(params.nms_iou))
    idx = np.array(idx).reshape(-1)
    boxes = [{"x1": float(x1[i]), "y1": float(y1[i]), "x2": float(x2[i]), "y2": float(y2[i]),
              "confidence": float(score[i])} for i in idx]
    boxes.sort(key=lambda b: -b["confidence"])
    boxes = filter_false_positives(boxes, width, height, params)
    return boxes[: params.max_detections]


def detect(image: np.ndarray, params: ScanParams) -> list[dict]:
    """Return boxes in pixel coords: [{x1,y1,x2,y2,confidence}], best first."""
    session = _get_model()
    try:
        tensor, scale, pad_x, pad_y = preprocess(image, _input_size)
        with _lock:  # one inference at a time: bounds memory and CPU on a small instance
            output = session.run(None, {_input_name: tensor})[0]
        height, width = image.shape[:2]
        return postprocess(output, scale, pad_x, pad_y, width, height, params)
    except Exception as exc:  # noqa: BLE001
        raise DetectorUnavailable("Detection failed.") from exc
