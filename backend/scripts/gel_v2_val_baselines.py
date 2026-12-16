"""Validation-list baselines for the pre-registered GEL V2 criteria (original detector vs PIO V1), same evaluator the Kaggle notebook uses.

  python scripts/gel_v2_val_baselines.py            # needs ultralytics + onnxruntime (training env; the production venv does not have ultralytics)
Reads datasets/prepared/poultryscan_gel_v2_experimental/val_selection.txt only (never the test or held-out lists).
"""
import hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); BACKEND = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(BACKEND, "training", "gel_v2"))
import count_eval  # noqa: E402
from ultralytics import YOLO  # noqa: E402

SRC = os.path.join(BACKEND, "datasets", "prepared", "poultryscan_gel_v2_experimental")
MODELS = {"original": "models/chicken_counter.onnx", "pio_v1": "models/candidates/poultryscan_pio_yolo_v1.onnx"}
out = {"list": "val_selection.txt", "setting": {"conf": 0.35, "iou": 0.5, "match_iou": 0.5, "imgsz": 640}, "models": {}}
for name, rel in MODELS.items():
    p = os.path.join(BACKEND, rel)
    t = time.time()
    res = count_eval.count_eval(YOLO(p, task="detect"), SRC, "val_selection.txt")
    res.update(sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(), seconds=round(time.time() - t))
    out["models"][name] = res
    print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k not in ("by_group",)})
json.dump(out, open(os.path.join(BACKEND, "docs", "gel_v2", "val_baselines.json"), "w"), indent=1)
