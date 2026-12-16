"""QUALITATIVE survey (not a benchmark): run the three detectors over the photographs already stored locally by the application
(static/uploads/chicken_images, static/debug_uploads, static/farm-images). No labels exist for them, no AI provider is called, nothing is written
next to the photos. Output: docs/gel_v2/evaluation/local_scan_photo_survey.json  (file names + counts only; the images stay where they are).
Uses the application's own detector path with production defaults (conf 0.5 / NMS 0.5 / 50-box cap)."""
import glob
import json
import os
import sys

import cv2

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND)
from scan_cv import detector  # noqa: E402
from scan_cv.config import ScanParams  # noqa: E402

MODELS = {"original": "models/chicken_counter.onnx", "pio_v1": "models/candidates/poultryscan_pio_yolo_v1.onnx", "gel_v2": "models/candidates/poultryscan_gel_yolo_v2.onnx"}
DIRS = ["static/uploads/chicken_images", "static/debug_uploads", "static/farm-images"]
files = sorted(f for d in DIRS for ext in ("jpg", "jpeg", "png", "webp") for f in glob.glob(os.path.join(BACKEND, d, "**", f"*.{ext}"), recursive=True))
out = {"files": [os.path.relpath(f, BACKEND).replace(chr(92), "/") for f in files], "size": [], "counts": {}}
for f in files:
    im = cv2.imread(f)
    out["size"].append(None if im is None else [im.shape[1], im.shape[0]])
for label, path in MODELS.items():
    detector.EXPLICIT_OVERRIDE = True
    detector.MODEL_PATH = os.path.join(BACKEND, path)
    detector.reset()
    cs = []
    for f in files:
        im = cv2.imread(f)
        cs.append(None if im is None else len(detector.detect(im, ScanParams())))
    out["counts"][label] = cs
    print(label, "done", flush=True)
json.dump(out, open(os.path.join(BACKEND, "docs", "gel_v2", "evaluation", "local_scan_photo_survey.json"), "w"), indent=0)
print(len(files), "photos")
