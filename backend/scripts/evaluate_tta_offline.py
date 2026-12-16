"""Offline experiment (no provider): does test-time augmentation (flip / rotations) give the detector a box on chickens it misses?
For each transform the SAME loaded detector runs at the weak floor; boxes are mapped back to the original image and matched to the
hand-drawn evaluation-only references. Usage (from backend/): python scripts/evaluate_tta_offline.py"""
import json, os, sys
import cv2
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import dataclasses
from scan_cv import detector
from scan_cv.config import load_params
from scan_cv.counting import overlap
from scan_cv.quality import decode_image
from services.scan_validation_service import prepare_image

P = "research_local/regression_photos/"
def back(b, t, w, h):
    # w,h = ORIGINAL size. Map a box from the transformed image back to the original.
    x1, y1, x2, y2 = b["x1"], b["y1"], b["x2"], b["y2"]
    if t == "hflip": return dict(b, x1=w - x2, x2=w - x1)
    if t == "rot90cw":   # transformed (W'=h,H'=w): x' = h - y, y' = x  -> x = y', y = h - x'
        return dict(b, x1=y1, x2=y2, y1=h - x2, y2=h - x1)
    if t == "rot180": return dict(b, x1=w - x2, x2=w - x1, y1=h - y2, y2=h - y1)
    if t == "rot90ccw":  # x' = y, y' = w - x -> x = w - y', y = x'
        return dict(b, x1=w - y2, x2=w - y1, y1=x1, y2=x2)
T = {"hflip": lambda i: cv2.flip(i, 1), "rot90cw": lambda i: cv2.rotate(i, cv2.ROTATE_90_CLOCKWISE),
     "rot180": lambda i: cv2.rotate(i, cv2.ROTATE_180), "rot90ccw": lambda i: cv2.rotate(i, cv2.ROTATE_90_COUNTERCLOCKWISE)}
base = load_params(); weak = dataclasses.replace(base, min_confidence=min(base.weak_floor, base.min_confidence))
out = {}
for photo, ann in [("six_chicken_957152035.jpg", "six_chicken.annotation.json"), ("five_topdown_edge_958207255.jpg", "five_topdown.annotation.json")]:
    img = decode_image(prepare_image(open(P + photo, "rb").read())); h, w = img.shape[:2]
    refs = {k: dict(zip(("x1", "y1", "x2", "y2"), v)) for k, v in json.load(open(P + ann))["chickens"].items()}
    best = {k: {"identity": 0.0} for k in refs}
    for name, f in [("identity", lambda i: i)] + list(T.items()):
        boxes = detector.detect(f(img), weak)
        for b in boxes:
            bb = b if name == "identity" else back(b, name, w, h)
            for k, r in refs.items():
                if overlap(bb, r)[0] >= 0.4:
                    best[k][name] = max(best[k].get(name, 0), round(b["confidence"], 2))
    out[photo] = best
    print(photo); [print("  ", k, v) for k, v in best.items()]
