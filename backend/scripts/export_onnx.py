"""DEV-ONLY: export models/chicken_counter.pt to models/chicken_counter.onnx.

Usage (from backend/, with requirements-dev.txt installed): python scripts/export_onnx.py
Static 640x640 input, opset 17, float32. Re-run only if the .pt weights change, then re-run
scripts/compare_detectors.py to confirm the ONNX output still matches.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ultralytics import YOLO  # noqa: E402

root = os.path.join(os.path.dirname(__file__), "..", "models")
path = YOLO(os.path.join(root, "chicken_counter.pt")).export(
    format="onnx", imgsz=640, opset=17, simplify=False, dynamic=False, half=False)
print("exported:", path)
