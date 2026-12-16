"""Does client-side compression change detection? (offline, no provider request, no quota)

For each failure photo with hand-drawn evaluation-only references, the source is re-encoded the way the client would (Pillow, same IJG
quality scale as the browser's JPEG encoder), then run through the SAME server path a real upload takes (prepare_image -> pipeline.analyze,
providers stubbed unavailable, so identity verification is the on-device classifier only). Variants:

  A original (as given)      B optimized q0.92, long side <= 2560 (the client default)    C moderate q0.80
  D resolution-reduced: long side 1280, q0.85                                              E aggressive q0.60 (contrast, NOT used)

Matching to references is by image FRACTIONS, so differently sized variants are comparable. References were drawn by eye by the assistant
(not independent) on photos that also motivated earlier work, so this shows sensitivity to compression, not generalisation.

Usage (from backend/):  python scripts/evaluate_compression_detection.py [--out FILE.json]
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time

from PIL import Image, ImageOps

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from scan_cv import pipeline  # noqa: E402
from scan_cv.config import load_params  # noqa: E402
from scan_cv.counting import overlap  # noqa: E402
from services.scan_validation_service import prepare_image  # noqa: E402

PHOTOS = "research_local/regression_photos/"
SETS = [  # (file, annotation, reference space: size the annotation boxes are expressed in)
    ("six_chicken_957152035.jpg", "six_chicken.annotation.json", (1440, 1920)),
    ("five_topdown_edge_958207255.jpg", "five_topdown.annotation.json", (1440, 1920)),
    ("three_chicken_IMG_20261215_152049.jpg", "three_chicken.annotation.json", (3072, 4096)),
]
VARIANTS = {"A_original": None, "B_q92_max2560": (2560, 92), "C_q80_max2560": (2560, 80), "D_1280_q85": (1280, 85), "E_q60_max2560": (2560, 60)}


def reencode(src: bytes, spec):
    if spec is None:
        return src
    max_side, quality = spec
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(src))).convert("RGB")
    if max(image.size) > max_side:
        image.thumbnail((max_side, max_side), Image.LANCZOS)
    out = io.BytesIO()
    image.save(out, "JPEG", quality=quality)
    return out.getvalue()


def frac(b, w, h):
    return {"x1": b[0] / w, "y1": b[1] / h, "x2": b[2] / w, "y2": b[3] / h}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="research_local/diagnostics/compression_detection.json")
    a = ap.parse_args()
    params = load_params()
    rows = []
    for photo, ann_name, (rw, rh) in SETS:
        src = open(PHOTOS + photo, "rb").read()
        ann = json.load(open(PHOTOS + ann_name, encoding="utf-8"))
        refs = {k: frac(v, rw, rh) for k, v in ann["chickens"].items()}
        for name, spec in VARIANTS.items():
            data = reencode(src, spec)
            t = time.perf_counter()
            jpeg = prepare_image(data)
            r = pipeline.analyze(jpeg, "multiple", params=params, verifier=lambda b: None, object_verifier=lambda *x: None)
            seconds = time.perf_counter() - t
            W, H = r["image_width"], r["image_height"]
            dets = []
            for d in r["detections"]:
                bb = d["bounding_box"]
                dets.append({"x1": bb["x"] / W, "y1": bb["y"] / H, "x2": (bb["x"] + bb["width"]) / W, "y2": (bb["y"] + bb["height"]) / H})
            left, tp, ious = dict(refs), 0, []
            for d in dets:
                best = max(left.items(), key=lambda kv: overlap(d, kv[1])[0], default=None)
                if best and overlap(d, best[1])[0] >= 0.5:
                    ious.append(overlap(d, best[1])[0])
                    tp += 1
                    left.pop(best[0])
            rows.append({"photo": photo, "variant": name, "file_kb": round(len(data) / 1024), "analysed": [W, H],
                         "detected": len(dets), "tp": tp, "fp": len(dets) - tp, "missed": sorted(left),
                         "mean_iou": round(sum(ious) / len(ious), 3) if ious else None, "seconds": round(seconds, 2)})
            print(json.dumps(rows[-1]))
    json.dump({"note": "Pillow re-encoding; providers stubbed; references by eye; not independent", "rows": rows}, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
