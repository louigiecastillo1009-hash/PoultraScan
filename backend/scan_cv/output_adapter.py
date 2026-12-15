"""Decode the raw output tensor of a chicken-detector ONNX into one canonical layout.

Different YOLO exports return different shapes. Pointing the server at a new .onnx without checking this would make the
decoder read garbage (boxes and scores swapped) and silently miscount, so the layout is identified from the tensor shape
and anything unrecognised is REFUSED instead of guessed.

Canonical rows: (N, 5) = centre_x, centre_y, width, height, score  - in letterboxed input pixels, for ONE class.

Supported layouts (B = 1):
  channels-first   (1, 4 + C, N)   YOLOv8 / YOLO11 style, N = 8400 at 640. Score = the chicken class column.
  channels-last    (1, N, 4 + C)   the same values transposed.
  end-to-end       (1, K, 6)       x1, y1, x2, y2, score, class (already NMS-ed, e.g. YOLOv10-style). Unused rows score 0.
"""
from __future__ import annotations

import numpy as np


class UnsupportedOutput(ValueError):
    """The ONNX output is not a layout this server knows how to decode."""


def describe(shape) -> str:
    """Name the layout for a shape, or raise UnsupportedOutput. Pure shape logic, usable before any inference."""
    dims = [d for d in shape]
    if len(dims) != 3 or not all(isinstance(d, int) and d > 0 for d in dims) or dims[0] != 1:
        raise UnsupportedOutput(f"unsupported output shape {list(shape)} (need a static (1, a, b) tensor)")
    _, a, b = dims
    if b == 6 and a > 6:
        return "end_to_end"
    if a < b and a >= 5:
        return "channels_first"
    if b >= 5 and a > b:
        return "channels_last"
    raise UnsupportedOutput(f"unsupported output shape {dims}")


def canonical_rows(output: np.ndarray, class_index: int = 0, layout: str | None = None) -> np.ndarray:
    """Return (N, 5) float32 rows cx, cy, w, h, score for `class_index`. Raises UnsupportedOutput on unknown layouts.
    `layout` is the name `describe()` returned when the model was loaded; pass it so decoding never re-guesses per frame."""
    layout = layout or describe(output.shape)
    out = output[0]
    if layout == "end_to_end":
        keep = out[:, 5] == class_index
        x1, y1, x2, y2, score = (out[keep, i] for i in range(5))
        return np.stack([(x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1, score], axis=1).astype(np.float32)
    pred = out.T if layout == "channels_first" else out                  # (N, 4 + C)
    classes = pred.shape[1] - 4
    if not 0 <= class_index < classes:
        raise UnsupportedOutput(f"class index {class_index} not in the model's {classes} class column(s)")
    return np.concatenate([pred[:, :4], pred[:, 4 + class_index:5 + class_index]], axis=1).astype(np.float32, copy=False)
