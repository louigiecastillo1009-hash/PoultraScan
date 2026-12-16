"""Local diagnostic: draw every detection stage for ONE photo (offline, no provider call). Output goes to a folder you choose
(default research_local/diagnostics, git-ignored); nothing here is a production result image.

Panels: original (+ optional reference boxes) | raw candidates before NMS | confidence filter + NMS (production) | same at the
weak floor | object verification (on-device classifier; providers stubbed unavailable) | final detections after validation.

Usage (from backend/):  python scripts/diagnose_detection_stages.py PHOTO [--annotation FILE.json] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scan_cv import detector, output_adapter, pipeline  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.quality import decode_image  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

GREEN, RED, ORANGE, YELLOW, BLUE, GREY = (60, 180, 60), (50, 50, 220), (0, 140, 255), (0, 220, 255), (220, 120, 40), (160, 160, 160)


def draw(img, box, colour, text="", thick=4):
    x1, y1, x2, y2 = (int(box[k]) for k in ("x1", "y1", "x2", "y2"))
    cv2.rectangle(img, (x1, y1), (x2, y2), colour, thick)
    if text:
        cv2.putText(img, text, (x1 + 4, max(24, y1 + 26)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, colour, 2, cv2.LINE_AA)


def panel(base, title, boxes_colours):
    img = base.copy()
    for box, colour, text in boxes_colours:
        draw(img, box, colour, text)
    img = cv2.resize(img, (img.shape[1] // 3, img.shape[0] // 3), interpolation=cv2.INTER_AREA)
    cv2.rectangle(img, (0, 0), (img.shape[1], 26), (30, 30, 30), -1)
    cv2.putText(img, title, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("photo")
    ap.add_argument("--annotation", default="")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "research_local", "diagnostics"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    prepared = prepare_image(open(a.photo, "rb").read())
    image = decode_image(prepared)
    H, W = image.shape[:2]
    params = load_params()
    session = detector._get_model()
    tensor, scale, pad_x, pad_y = detector.preprocess(image, detector._input_size)
    out = session.run(None, {detector._input_name: tensor})[0]
    pred = output_adapter.canonical_rows(out, detector._class_index, detector._layout)

    def boxes_at(floor):
        rows = pred[pred[:, 4] >= floor]
        cx, cy, w, h, s = rows.T
        x1 = np.clip((cx - w / 2 - pad_x) / scale, 0, W); x2 = np.clip((cx + w / 2 - pad_x) / scale, 0, W)
        y1 = np.clip((cy - h / 2 - pad_y) / scale, 0, H); y2 = np.clip((cy + h / 2 - pad_y) / scale, 0, H)
        return [{"x1": float(p), "y1": float(q), "x2": float(r), "y2": float(t), "confidence": float(u)} for p, q, r, t, u in zip(x1, y1, x2, y2, s)]

    def nms(boxes, floor):
        rects = [[b["x1"], b["y1"], b["x2"] - b["x1"], b["y2"] - b["y1"]] for b in boxes]
        idx = np.array(cv2.dnn.NMSBoxes(rects, [b["confidence"] for b in boxes], floor, params.nms_iou)).reshape(-1) if boxes else []
        return sorted((boxes[i] for i in idx), key=lambda b: -b["confidence"])

    gt = []
    if a.annotation and os.path.exists(a.annotation):
        ref = json.load(open(a.annotation, encoding="utf-8"))
        s = W / ref["image_size_original"][0]
        gt = [({"x1": v[0] * s, "y1": v[1] * s, "x2": v[2] * s, "y2": v[3] * s}, GREEN, n) for n, v in ref["chickens"].items()]
    raw = boxes_at(0.10)
    strong = nms(boxes_at(params.min_confidence), params.min_confidence)
    weak_nms = nms(boxes_at(params.weak_floor), params.weak_floor)
    calls = []
    r = pipeline.analyze(prepared, "multiple", params=params, verifier=lambda b: None,
                         object_verifier=lambda img, prompt, parse: calls.append(1) or None)
    cands = (r["count_audit"].get("object_validation") or {}).get("candidates", [])
    ov = [(c["box"], GREEN if c["state"] == "VERIFIED_CHICKEN" else RED if c["state"] == "NOT_CHICKEN" else YELLOW,
           f"{c['state'][:8]} det {c['detector_confidence']} clf {None if c.get('classifier') is None else round(c['classifier'], 2)}")
          for c in cands]
    final = [({"x1": d["bounding_box"]["x"], "y1": d["bounding_box"]["y"], "x2": d["bounding_box"]["x"] + d["bounding_box"]["width"],
               "y2": d["bounding_box"]["y"] + d["bounding_box"]["height"]},
              GREEN if d["valid"] else ORANGE, f"#{d['detection_id']} {d['validation_status']} {d['confidence']}")
             for d in r["detections"]]
    panels = [
        panel(image, "1 original + reference boxes (evaluation only)", gt),
        panel(image, f"2 raw candidates >=0.10 before NMS ({len(raw)})", [(b, BLUE, f"{b['confidence']:.2f}") for b in raw[:30]]),
        panel(image, f"3 conf >= {params.min_confidence} + NMS (production)", [(b, RED, f"{b['confidence']:.2f}") for b in strong]),
        panel(image, f"4 weak floor {params.weak_floor} + NMS", [(b, RED if b['confidence'] >= params.min_confidence else ORANGE, f"{b['confidence']:.2f}") for b in weak_nms]),
        panel(image, "5 object verification (local classifier)", ov),
        panel(image, "6 final detections after validation", final),
    ]
    sheet = np.vstack([np.hstack(panels[:3]), np.hstack(panels[3:])])
    name = os.path.splitext(os.path.basename(a.photo))[0]
    path = os.path.join(a.out, f"{name}_stages.png")
    cv2.imwrite(path, sheet)
    print("wrote", os.path.abspath(path), sheet.shape, "| provider calls attempted:", len(calls))


if __name__ == "__main__":
    main()
