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

from . import output_adapter
from .config import ScanParams

BACKEND_DIR = os.path.dirname(os.path.dirname(__file__))
# The existing production detector. SCAN_DETECTOR_MODEL (an explicit file path) still overrides it exactly as before.
MODEL_PATH = os.getenv("SCAN_DETECTOR_MODEL", os.path.join(BACKEND_DIR, "models", "chicken_counter.onnx"))
EXPLICIT_OVERRIDE = bool(os.getenv("SCAN_DETECTOR_MODEL"))
PAD_VALUE = 114

_session = None
_input_name = None
_input_size = 640
_layout = "channels_first"       # output layout of the loaded model (see output_adapter); the legacy layout by default
_class_index = 0
_active = {"mode": "legacy", "path": None, "fallback_reason": None, "requested": "legacy"}
_lock = threading.Lock()
logger = logging.getLogger("poultry.cv")


class DetectorUnavailable(RuntimeError):
    """Raised when the detection model cannot be loaded or run."""


def _threads() -> int:
    try:
        return max(1, int(os.getenv("SCAN_ONNX_THREADS", "1")))
    except ValueError:
        return 1


def requested_mode() -> str:
    """CHICKEN_DETECTOR_MODEL: `legacy` (default, the existing detector) or `candidate`. Anything else means legacy."""
    return "candidate" if os.getenv("CHICKEN_DETECTOR_MODEL", "legacy").strip().lower() == "candidate" else "legacy"


def candidate_path() -> str | None:
    raw = os.getenv("CHICKEN_DETECTOR_CANDIDATE_PATH", "").strip()
    if not raw:
        return None
    return raw if os.path.isabs(raw) else os.path.join(BACKEND_DIR, raw)


def sidecar_metadata(path: str) -> dict:
    """`<model>_metadata.json` written by the training notebook, if present (version, classes, provenance)."""
    import json
    side = os.path.splitext(path)[0] + "_metadata.json"
    try:
        with open(side, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _create_session(path: str):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = _threads()   # a 0.5 CPU instance gains nothing from more
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False        # return buffers instead of hoarding them
    options.enable_mem_pattern = False
    options.log_severity_level = 3
    return ort.InferenceSession(path, options, providers=["CPUExecutionProvider"])


def _validated(session) -> tuple[int, str]:
    """Refuse a model whose contract this server cannot decode. Returns (input size, output layout)."""
    shape = session.get_inputs()[0].shape
    if len(shape) != 4 or not all(isinstance(d, int) for d in shape[1:]) or shape[1] != 3 or shape[2] != shape[3]:
        raise DetectorUnavailable(f"unsupported detector input shape {shape}")
    return int(shape[2]), output_adapter.describe(session.get_outputs()[0].shape)   # raises UnsupportedOutput


def _select() -> tuple[str, str, str | None]:
    """(path, mode, fallback_reason). Rollback = unset CHICKEN_DETECTOR_MODEL (or set it to `legacy`)."""
    if EXPLICIT_OVERRIDE:
        return MODEL_PATH, "override", None
    if requested_mode() == "candidate":
        cand = candidate_path()
        if not cand:
            return MODEL_PATH, "legacy", "candidate requested but CHICKEN_DETECTOR_CANDIDATE_PATH is not set"
        if not os.path.exists(cand):
            return MODEL_PATH, "legacy", "candidate requested but its file is missing"
        return cand, "candidate", None
    return MODEL_PATH, "legacy", None


def reset() -> None:
    """Drop the loaded session so the next call re-reads the configuration (tests, controlled switching)."""
    global _session
    with _lock:
        _session = None


def _get_model():
    """Returns the ONNX session, creating it once (thread-safe). A candidate that fails validation falls back to legacy."""
    global _session, _input_name, _input_size, _layout, _class_index, _active
    with _lock:
        if _session is None:
            path, mode, reason = _select()
            if not os.path.exists(path):
                raise DetectorUnavailable("Detection model file is missing.")
            try:
                from utils.runtime_info import snapshot
                before, started = snapshot(), time.perf_counter()
                try:
                    session = _create_session(path)
                    size, layout = _validated(session)
                except Exception as exc:  # noqa: BLE001
                    if mode != "candidate":
                        raise
                    logger.warning("candidate detector rejected (%s); using the legacy detector", exc)
                    path, mode, reason = MODEL_PATH, "legacy", f"candidate rejected: {exc}"
                    session = _create_session(path)
                    size, layout = _validated(session)
                index = sidecar_metadata(path).get("chicken_class_index", 0)
                _input_size, _layout = size, layout
                _class_index = index if isinstance(index, int) and index >= 0 else 0
                _input_name = session.get_inputs()[0].name
                _active = {"mode": mode, "path": path, "fallback_reason": reason, "requested": requested_mode()}
                _session = session
                after = snapshot()
                logger.info("detector (%s) loaded in %.1fs rss_mb %s -> %s (container limit %s MB)", mode,
                            time.perf_counter() - started, before["rss_mb"], after["rss_mb"], after["memory_limit_mb"])
            except DetectorUnavailable:
                raise
            except Exception as exc:  # noqa: BLE001
                raise DetectorUnavailable("Detection model failed to load.") from exc
        return _session


_hash_cache: dict = {}


def model_info(with_hash: bool = False) -> dict:
    """Which detector is active and what it is (no secrets). Hashing is optional: it reads the whole 12 MB file once."""
    import hashlib
    path = _active["path"] or _select()[0]
    info = {"mode": _active["mode"], "requested": requested_mode(), "file": os.path.basename(path), "present": os.path.exists(path),
            "fallback_reason": _active["fallback_reason"], "loaded": _session is not None}
    if os.path.exists(path):
        info["size_mb"] = round(os.path.getsize(path) / 1048576, 2)
        meta = sidecar_metadata(path)
        info["version"] = meta.get("version") or meta.get("name") or ("legacy" if info["mode"] == "legacy" else "unversioned")
        if with_hash:
            key = (path, os.path.getsize(path), int(os.path.getmtime(path)))
            if key not in _hash_cache:
                h = hashlib.sha256()
                with open(path, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                _hash_cache[key] = h.hexdigest()
            info["sha256"] = _hash_cache[key]
    return info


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
    pred = output_adapter.canonical_rows(output, _class_index, _layout)  # (N, 5): cx, cy, w, h, score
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


# --------------------------------------------------------------------------------------------
# Enhanced (tiled) detection. Runs the SAME model on native-resolution tiles so small birds in a
# large photo are not shrunk away by the 640 px letterbox. It is a second stage: the standard
# result is always computed first, and tiling is skipped for ordinary photos.
# --------------------------------------------------------------------------------------------

def tile_grid(width: int, height: int, tile: int, overlap: float, max_tiles: int):
    """Overlapping tile origins covering the image. Returns (tiles, tile_size) or (None, tile) if
    the image would need more than max_tiles even with larger tiles (refused, never truncated)."""
    def starts(length: int, size: int) -> list[int]:
        if length <= size:
            return [0]
        step = max(1, int(size * (1 - overlap)))
        xs = list(range(0, length - size, step))
        return xs + [length - size]

    while True:
        xs, ys = starts(width, tile), starts(height, tile)
        if len(xs) * len(ys) <= max_tiles:
            return [(x, y, min(tile, width - x), min(tile, height - y)) for y in ys for x in xs], tile
        if tile >= 1280:
            return None, tile
        tile = int(tile * 1.25)


def _touches_interior_edge(b: dict, tx: int, ty: int, tw: int, th: int, W: int, H: int, m: float = 3.0) -> bool:
    """True when a box is cut by a tile border that is not the image border (a bird sliced in two)."""
    return ((b["x1"] <= m and tx > 0) or (b["y1"] <= m and ty > 0)
            or (b["x2"] >= tw - m and tx + tw < W) or (b["y2"] >= th - m and ty + th < H))


def merge_boxes(boxes: list[dict], params: ScanParams) -> list[dict]:
    """Remove duplicates of the same bird seen by several tiles / the standard pass, without
    suppressing neighbours: NMS at the configured IoU, then drop boxes mostly inside a stronger one."""
    if not boxes:
        return []
    boxes = sorted(boxes, key=lambda b: -b["confidence"])
    rects = [[b["x1"], b["y1"], b["x2"] - b["x1"], b["y2"] - b["y1"]] for b in boxes]
    idx = np.array(cv2.dnn.NMSBoxes(rects, [b["confidence"] for b in boxes], 0.0, float(params.nms_iou))).reshape(-1)
    kept = [boxes[i] for i in sorted(idx)]
    return filter_false_positives(kept, 10 ** 9, 10 ** 9, _lenient(params))


def _lenient(params: ScanParams) -> ScanParams:
    from dataclasses import replace
    return replace(params, min_box_side_fraction=0.0, min_aspect=0.0, max_aspect=1e9)


def detect_tiled(image: np.ndarray, params: ScanParams) -> tuple[list[dict], dict]:
    """Sequential tiled inference, bounded by max_tiles and a time budget."""
    height, width = image.shape[:2]
    tiles, size = tile_grid(width, height, params.tile_size, params.tile_overlap, params.max_tiles)
    info = {"tiles": 0, "tile_size": size, "refused": tiles is None, "timed_out": False}
    if tiles is None:
        return [], info
    session = _get_model()
    out_boxes: list[dict] = []
    started = time.monotonic()
    for tx, ty, tw, th in tiles:
        if time.monotonic() - started > params.tile_time_budget_s:
            info["timed_out"] = True
            break
        crop = image[ty:ty + th, tx:tx + tw]                         # a view: no copy
        tensor, scale, pad_x, pad_y = preprocess(crop, _input_size)
        with _lock:
            output = session.run(None, {_input_name: tensor})[0]
        info["tiles"] += 1
        for b in postprocess(output, scale, pad_x, pad_y, tw, th, params):
            if (b["x2"] - b["x1"]) * (b["y2"] - b["y1"]) > params.tile_max_box_fraction * tw * th:
                continue                                              # building-sized box, not a small bird
            if _touches_interior_edge(b, tx, ty, tw, th, width, height):
                continue
            out_boxes.append({"x1": b["x1"] + tx, "y1": b["y1"] + ty, "x2": b["x2"] + tx,
                              "y2": b["y2"] + ty, "confidence": b["confidence"]})
    return out_boxes, info


def _typical_long_side(boxes: list[dict]) -> float:
    sides = sorted(max(b["x2"] - b["x1"], b["y2"] - b["y1"]) for b in boxes)
    return sides[len(sides) // 2]


def enhance(image: np.ndarray, standard: list[dict], params: ScanParams,
            enhanced: bool | None = None) -> tuple[list[dict], dict]:
    """Decide whether to add tiled detection to an existing standard result.

    enhanced=True forces it (manual request), False forbids it, None lets the image decide. An empty
    standard result is a reason to look closer on a large photo, not proof that no chickens exist.
    """
    info = {"mode": "standard", "tiles": 0, "reason": None}
    if enhanced is False or (enhanced is None and params.enhanced_detection == "off"):
        return standard, info
    height, width = image.shape[:2]
    long_side = max(height, width)
    if enhanced is None:
        if long_side < params.tiling_min_side:
            return standard, info
        if standard and _typical_long_side(standard) >= params.small_box_fraction * long_side:
            return standard, info
        info["reason"] = "no_detections" if not standard else "small_detections"
    else:
        if long_side < params.tile_size * 1.25:
            info["reason"] = "image_too_small_to_tile"
            return standard, info
        info["reason"] = "requested"
    tiled, tinfo = detect_tiled(image, params)
    info.update(tiles=tinfo["tiles"], tile_size=tinfo["tile_size"], timed_out=tinfo["timed_out"],
                refused=tinfo["refused"])
    if tinfo["refused"] or not tinfo["tiles"]:
        return standard, info
    info["mode"] = "enhanced"
    merged = merge_boxes(standard + tiled, params)
    return merged[: max(params.max_detections, 200)], info
