"""Chicken instance masks for BACKEND measurement. The app still shows bounding boxes.

Method: the existing chicken detector supplies one box per chicken (it is the only model trained
specifically on chickens), and MobileSAM (Apache-2.0, ONNX, ~44 MB) turns each box into a mask. So a
mask always belongs to the same chicken as its box, a person, scale or cage next to the bird is only
included if it lies inside that chicken's box, and nothing here can invent a chicken the detector did
not find. Run only on submitted photos, never on live camera frames.

Two engines, chosen by measurement (see engine()):
- "sam": MobileSAM masks. Best quality, but measured at ~2.5 s per photo on a fast desktop CPU and a
  process peak of ~330 MB (about +200 MB over the loaded sessions, even with the ONNX arena disabled).
- "grabcut": OpenCV GrabCut inside each box. ~0.4 s, ~+13 MB. Good on most birds but it can lock onto
  the background, so a mask that misses the middle of its own box is rejected.
On a host without ~480 MB of headroom (Render 512 MB) the default is grabcut. Inference is serialised
by a lock (one run at a time).

Every number returned is in pixels or ratios of the photo. Physical units are never produced here.
`sam_score` is the model's own estimate of mask quality, not a measured accuracy.
"""
from __future__ import annotations

import logging
import os
import threading

import cv2
import numpy as np

logger = logging.getLogger("poultry.seg")

_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "segmentation")
ENCODER_PATH = os.getenv("SCAN_SEG_ENCODER", os.path.join(_DIR, "mobile_sam_image_encoder.onnx"))
DECODER_PATH = os.getenv("SCAN_SEG_DECODER", os.path.join(_DIR, "sam_mask_decoder_single.onnx"))

SAM_SIDE = 1024
MAX_MASKS = 8                     # highest-confidence boxes only: bounds decoder time per photo
MIN_SAM_SCORE = 0.70
MIN_FILL, MAX_FILL = 0.08, 0.98   # mask area / box area outside this is not a plausible body mask
CLIP_PAD = 0.05                   # a mask may extend 5 % of the box size beyond the box
CONTOUR_POINTS = 48

_enc = _dec = None
_load_failed = False
_lock = threading.Lock()


def enabled() -> bool:
    return os.getenv("SCAN_SEGMENTATION", "true").lower() not in ("0", "false", "no", "off")


SAM_PEAK_MB = 330                 # measured peak process size while MobileSAM encodes one photo (see bench)
SAM_MIN_HEADROOM_MB = 480         # SAM only where the host has this much memory left; else GrabCut


def memory_headroom_mb() -> float | None:
    """Memory this process may still use (container limit minus current use), or None if unknown."""
    try:
        import psutil

        rss = psutil.Process().memory_info().rss / 1e6
        limit = None
        for path in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
            if os.path.exists(path):
                raw = open(path).read().strip()
                if raw.isdigit() and int(raw) < 1 << 50:
                    limit = int(raw) / 1e6
                    break
        if limit is None:
            limit = psutil.virtual_memory().total / 1e6
        return max(0.0, limit - rss)
    except Exception:  # noqa: BLE001
        return None


def engine() -> str:
    """"sam" (MobileSAM masks) or "grabcut". SCAN_SEG_ENGINE forces one; by default MobileSAM is used only
    when the host has room for its ~200 MB peak, so a small instance never risks being killed."""
    forced = os.getenv("SCAN_SEG_ENGINE", "auto").lower()
    if forced in ("sam", "grabcut"):
        return forced
    headroom = memory_headroom_mb()
    return "sam" if headroom is not None and headroom >= SAM_MIN_HEADROOM_MB and available_sam() else "grabcut"


def _load() -> bool:
    global _enc, _dec, _load_failed
    if _enc is not None or _load_failed:
        return _enc is not None
    try:
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.enable_cpu_mem_arena = False      # the memory saver: see module docstring
        options.enable_mem_pattern = False
        _enc = ort.InferenceSession(ENCODER_PATH, options, providers=["CPUExecutionProvider"])
        _dec = ort.InferenceSession(DECODER_PATH, options, providers=["CPUExecutionProvider"])
    except Exception as exc:  # noqa: BLE001 - a missing or broken model must never break a scan
        _load_failed = True
        logger.warning("segmentation unavailable: %s", type(exc).__name__)
        return False
    return True


def available_sam() -> bool:
    return _enc is not None or (not _load_failed and os.path.exists(ENCODER_PATH) and os.path.exists(DECODER_PATH))


def available() -> bool:
    return enabled() and (engine() == "grabcut" or available_sam())


def _raw_masks(image: np.ndarray, boxes: list[dict]) -> list[tuple[np.ndarray, float]]:
    h, w = image.shape[:2]
    scale = SAM_SIDE / max(h, w)
    small = cv2.resize(image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_LINEAR)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32)
    embedding = _enc.run(None, {"input_image": rgb})[0]
    del rgb, small
    out = []
    for box in boxes:
        points = np.array([[[box["x1"] * scale, box["y1"] * scale], [box["x2"] * scale, box["y2"] * scale]]],
                          np.float32)
        masks, scores, _ = _dec.run(None, {
            "image_embeddings": embedding, "point_coords": points,
            "point_labels": np.array([[2, 3]], np.float32),          # SAM box prompt: top-left, bottom-right
            "mask_input": np.zeros((1, 1, 256, 256), np.float32), "has_mask_input": np.zeros(1, np.float32),
            "orig_im_size": np.array([h, w], np.float32),
        })
        out.append((masks[0, 0] > 0, float(scores[0, 0])))
    return out


def _clean(mask: np.ndarray, box: dict) -> np.ndarray:
    """Clip to the chicken's own (slightly padded) box, drop specks, keep the piece at the box centre."""
    h, w = mask.shape
    bw, bh = box["x2"] - box["x1"], box["y2"] - box["y1"]
    x1, y1 = max(0, int(box["x1"] - CLIP_PAD * bw)), max(0, int(box["y1"] - CLIP_PAD * bh))
    x2, y2 = min(w, int(box["x2"] + CLIP_PAD * bw)), min(h, int(box["y2"] + CLIP_PAD * bh))
    clipped = np.zeros(mask.shape, dtype=np.uint8)
    clipped[y1:y2, x1:x2] = mask[y1:y2, x1:x2]
    count, labels, stats, _ = cv2.connectedComponentsWithStats(clipped, connectivity=8)
    if count <= 2:
        return clipped.astype(bool)
    cx, cy = int((box["x1"] + box["x2"]) / 2), int((box["y1"] + box["y2"]) / 2)
    keep = labels[min(max(cy, 0), h - 1), min(max(cx, 0), w - 1)]
    if keep == 0:                                  # centre not on the mask: take the largest piece
        keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return labels == keep


def colour_signature(image: np.ndarray, mask: np.ndarray) -> list[float]:
    """Hue x saturation histogram of the chicken's own pixels (48 numbers): lets two photos be checked for
    plausibly showing the same bird. It is a consistency hint, never an identity."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], mask.astype(np.uint8), [12, 4], [0, 180, 0, 256]).flatten()
    total = hist.sum()
    return [round(float(v / total), 4) for v in hist] if total else []


def measure(mask: np.ndarray, box: dict, sam_score: float, image: np.ndarray | None = None) -> dict:
    """Pixel-space features of one mask, or {"reliable": False, ...} with the reason."""
    h, w = mask.shape
    area = float(mask.sum())
    box_area = max(1.0, (box["x2"] - box["x1"]) * (box["y2"] - box["y1"]))
    fill = area / box_area
    base = {"reliable": False, "sam_score": round(sam_score, 3), "mask_fill_of_box": round(fill, 3)}
    if area < 64:
        return {**base, "reason": "EMPTY_MASK"}
    if sam_score < MIN_SAM_SCORE:
        return {**base, "reason": "LOW_MASK_QUALITY"}
    if not (MIN_FILL <= fill <= MAX_FILL):
        return {**base, "reason": "IMPLAUSIBLE_MASK"}
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = max(contours, key=cv2.contourArea)
    (cx, cy), (rw, rh), angle = cv2.minAreaRect(contour)
    long_px, short_px = max(rw, rh), min(rw, rh)
    hull_area = cv2.contourArea(cv2.convexHull(contour))
    ys, xs = np.nonzero(mask)
    poly = cv2.approxPolyDP(contour, 0.003 * cv2.arcLength(contour, True), True).reshape(-1, 2)
    if len(poly) > CONTOUR_POINTS:                  # small enough to store and send
        poly = poly[np.linspace(0, len(poly) - 1, CONTOUR_POINTS).astype(int)]
    edge = 2
    sides = [name for name, hit in (("left", xs.min() <= edge), ("right", xs.max() >= w - 1 - edge),
                                    ("top", ys.min() <= edge), ("bottom", ys.max() >= h - 1 - edge)) if hit]
    return {
        **base, "reliable": True,
        "mask_area_px": int(area), "mask_area_fraction": round(area / (h * w), 5),
        "oriented_length_px": round(float(long_px), 1), "oriented_width_px": round(float(short_px), 1),
        "oriented_angle_deg": round(float(angle), 1),
        "length_to_width": round(float(long_px / short_px), 3) if short_px else None,
        "solidity": round(float(area / hull_area), 3) if hull_area else None,
        "centroid_norm": [round(float(cx) / w, 4), round(float(cy) / h, 4)],
        "contour_norm": [[round(float(x) / w, 4), round(float(y) / h, 4)] for x, y in poly],
        "touches_edge": sides,
        "colour_signature": colour_signature(image, mask) if image is not None else [],
    }


def segment(image: np.ndarray, boxes: list[dict]) -> list[dict | None]:
    """One result per box, in the same order. None = not attempted (model missing or beyond MAX_MASKS)."""
    results: list[dict | None] = [None] * len(boxes)
    if not boxes or not enabled():
        return results
    which = engine()
    if which == "sam" and not _load():
        which = "grabcut"
    order = sorted(range(len(boxes)), key=lambda i: -boxes[i]["confidence"])[:MAX_MASKS]
    chosen = [boxes[i] for i in order]
    try:
        with _lock:
            raw = _raw_masks(image, chosen) if which == "sam" else _grabcut_masks(image, chosen)
    except Exception as exc:  # noqa: BLE001
        logger.warning("segmentation failed: %s", type(exc).__name__)
        return results
    for index, box, (mask, score) in zip(order, chosen, raw):
        results[index] = {**measure(_clean(mask, box), box, score, image), "engine": which}
    return results


# ---------------------------------------------------------------------------------------------------
# Lightweight engine: box-initialised GrabCut (OpenCV only, no model file, a few MB of memory).
# ---------------------------------------------------------------------------------------------------
GRABCUT_SIDE = 256            # working size of the crop; the mask is scaled back up to the photo
GRABCUT_ITERATIONS = 4


def _grabcut_masks(image: np.ndarray, boxes: list[dict]) -> list[tuple[np.ndarray, float]]:
    h, w = image.shape[:2]
    out = []
    for box in boxes:
        bw, bh = box["x2"] - box["x1"], box["y2"] - box["y1"]
        px, py = int(0.10 * bw), int(0.10 * bh)
        x1, y1 = max(0, int(box["x1"]) - px), max(0, int(box["y1"]) - py)
        x2, y2 = min(w, int(box["x2"]) + px), min(h, int(box["y2"]) + py)
        crop = image[y1:y2, x1:x2]
        if crop.size == 0 or min(crop.shape[:2]) < 8:
            out.append((np.zeros((h, w), bool), 0.0))
            continue
        scale = min(1.0, GRABCUT_SIDE / max(crop.shape[:2]))
        small = cv2.resize(crop, (max(8, round(crop.shape[1] * scale)), max(8, round(crop.shape[0] * scale))),
                           interpolation=cv2.INTER_AREA)
        sh, sw = small.shape[:2]
        rect = (max(1, round((box["x1"] - x1) * scale)), max(1, round((box["y1"] - y1) * scale)),
                max(2, min(sw - 2, round(bw * scale))), max(2, min(sh - 2, round(bh * scale))))
        mask = np.zeros((sh, sw), np.uint8)
        try:
            cv2.grabCut(small, mask, rect, np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64),
                        GRABCUT_ITERATIONS, cv2.GC_INIT_WITH_RECT)
        except cv2.error:
            out.append((np.zeros((h, w), bool), 0.0))
            continue
        fg = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        full = np.zeros((h, w), bool)
        up = cv2.resize(fg, (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_NEAREST).astype(bool)
        full[y1:y2, x1:x2] = up
        # GrabCut has no quality score. Use a conservative stand-in so measure() still rejects implausible
        # masks (empty, whole box, specks); it is NOT a probability and is labelled as such via `engine`.
        cy, cx = int((box["y1"] + box["y2"]) / 2), int((box["x1"] + box["x2"]) / 2)
        # A mask that misses the middle of its own box has latched onto the background (seen on a black bird
        # against grass): report it as low quality so it is never used.
        out.append((full, 0.8 if full[min(cy, h - 1), min(cx, w - 1)] else 0.0))
    return out
