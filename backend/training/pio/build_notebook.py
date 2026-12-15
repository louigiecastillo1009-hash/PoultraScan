"""Builds train_pio_yolo.ipynb and training_config.yaml from ONE source of truth (this file), so they cannot drift.

    python training/pio/build_notebook.py

The notebook is self-contained (it can be uploaded to Kaggle on its own). It runs in two modes chosen by RUN_MODE:
  "smoke" - a tiny, fast run to prove the data / config / export plumbing (also used to test the notebook on a laptop CPU)
  "full"  - the real fine-tune (needs a GPU; refuses to start on CPU unless ALLOW_CPU_TRAINING=1)
Nothing here is a trained model: it only produces one when you run it.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CONFIG = {
    "run_name": "poultryscan_pio_yolo_v1",
    "base_weights": "yolov8n.pt",          # COCO-pretrained YOLOv8 Nano: same family and ONNX contract as the production detector
    "imgsz": 640,
    "epochs": 50,
    "patience": 15,
    "batch": 16,
    "seed": 0,
    "deterministic": True,
    "amp": True,
    "workers": 2,
    "optimizer": "auto",
    "cos_lr": False,
    "close_mosaic": 10,
    "save_period": 5,
    "single_cls": True,
    # augmentation: moderate, farmer-camera-like (no flipud: chickens are never upside down; no mixup / heavy occlusion)
    "hsv_h": 0.015, "hsv_s": 0.5, "hsv_v": 0.3, "degrees": 5.0, "translate": 0.1, "scale": 0.4, "shear": 0.0,
    "perspective": 0.0005, "flipud": 0.0, "fliplr": 0.5, "mosaic": 1.0, "mixup": 0.0, "copy_paste": 0.0,
    "smoke": {"epochs": 1, "fraction": 0.05, "imgsz": 640, "batch": 4, "workers": 0},
    "export": {"format": "onnx", "opset": 17, "simplify": False, "dynamic": False, "nms": False, "half": False},
    "parity_images": 20,
}

REQUIREMENTS = """# Training environment ONLY (Kaggle / a GPU machine). Never install these into the production backend.
# Kaggle already ships a CUDA build of torch/torchvision: do NOT pin or reinstall them there.
ultralytics==8.4.87        # the version that exported the production detector (see models/chicken_counter.onnx metadata)
onnx>=1.16
onnxruntime>=1.18
pyyaml
pandas
opencv-python-headless
"""


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.strip("\n").splitlines(True)}


cells = []

cells.append(md("""
# PoultryScan - PIO chicken detector fine-tune (YOLOv8n, single class)

**Status of this file: a runnable recipe. It is not a trained model.** A model exists only after you run the full mode on a GPU.

| Step | Where it runs |
|---|---|
| Dataset audit and preparation | your laptop (`scripts/audit_pio_dataset.py`, `scripts/prepare_pio_dataset.py`) |
| Training (this notebook) | Kaggle GPU |
| Evaluation against the production detector | your laptop (`scripts/evaluate_pio_detector.py`) |
| Inference | ONNX Runtime on the server, unchanged |

## Set-up on Kaggle (once)
1. On your laptop run `python scripts/prepare_pio_dataset.py`. It writes `backend/datasets/prepared/pio_detection/`.
2. Zip **only** these from that folder: `images/`, `labels/`, `data.yaml`, `manifest.csv`, `preparation_report.json`.
   **Do not** upload `backend/datasets/PIO/` (the raw dataset), `unlabeled_test_2025/` (no labels, not needed), `.cache` files, or anything with credentials.
3. Kaggle -> *Datasets -> New dataset* -> upload the zip, name it `pio-detection-prepared`, keep it **Private**.
4. *Create a notebook*, then *File -> Import notebook* and choose `train_pio_yolo.ipynb`.
5. Notebook sidebar -> *Add input* -> your `pio-detection-prepared` dataset. *Session options -> Accelerator* -> **GPU T4 x2** or **P100**. *Internet* -> **On** (needed once to download `yolov8n.pt`; or upload that file as an input and set `BASE_WEIGHTS`).
6. *Run all*. No Kaggle API key or credentials are needed or used.

If the session stops: re-run the notebook with `RESUME = True` in the settings cell and it continues from `last.pt` (`save_period` also keeps periodic checkpoints). Download `/kaggle/working/poultryscan_pio_yolo_v1_artifacts.zip` when it finishes.

**Rules built in:** the `test` split is never used here (no tuning, no early stopping, no checkpoint choice). Selection uses the `val` split only. The final comparison against the production detector happens on your laptop, after the thresholds are frozen.
"""))

cells.append(md("## Settings"))
cells.append(code('''
import os, json, sys, time, platform, glob, hashlib, shutil, subprocess

CONFIG = json.loads(r"""%s""")

# --- the only things you normally change -------------------------------------------------------------
RUN_MODE = os.environ.get("PIO_RUN_MODE", "smoke")        # "smoke" first, then "full"
RESUME = os.environ.get("PIO_RESUME", "0") == "1"          # continue an interrupted full run from last.pt
BASE_WEIGHTS = os.environ.get("PIO_BASE_WEIGHTS", CONFIG["base_weights"])   # or a path to an uploaded .pt
ALLOW_CPU_TRAINING = os.environ.get("PIO_ALLOW_CPU", "0") == "1"           # laptop smoke tests only
WORKDIR = os.environ.get("PIO_WORKDIR", "/kaggle/working" if os.path.isdir("/kaggle/working") else os.path.abspath("pio_work"))
DATASET_DIR = os.environ.get("PIO_DATASET_DIR", "")        # leave empty to auto-detect under /kaggle/input
RUN_FINAL_TEST = False                                     # keep False. The test split is for the laptop comparison only.
# -----------------------------------------------------------------------------------------------------
os.makedirs(WORKDIR, exist_ok=True)
print("RUN_MODE =", RUN_MODE, "| RESUME =", RESUME, "| BASE_WEIGHTS =", BASE_WEIGHTS, "| WORKDIR =", WORKDIR)
''' % json.dumps(CONFIG, indent=2)))

cells.append(md("## A. Environment verification"))
cells.append(code('''
import importlib
def pkg(name):
    try: return importlib.import_module(name).__version__
    except Exception as e: return f"NOT INSTALLED ({type(e).__name__})"

if pkg("ultralytics").startswith("NOT"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "ultralytics==8.4.87", "onnx", "onnxruntime"], check=False)

import torch
ENV = {
    "python": platform.python_version(), "platform": platform.platform(),
    "torch": torch.__version__, "cuda_available": torch.cuda.is_available(), "cuda": torch.version.cuda,
    "ultralytics": pkg("ultralytics"), "onnx": pkg("onnx"), "onnxruntime": pkg("onnxruntime"),
    "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
    "gpu_memory_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1) if torch.cuda.is_available() else None,
    "free_disk_gb": round(shutil.disk_usage(WORKDIR).free / 1e9, 1),
}
print(json.dumps(ENV, indent=2))
if ENV["ultralytics"] != "8.4.87":
    print("WARNING: Ultralytics %s is not the version that exported the production detector (8.4.87); the ONNX contract is verified in step H anyway." % ENV["ultralytics"])
if RUN_MODE == "full" and not ENV["cuda_available"] and not ALLOW_CPU_TRAINING:
    raise SystemExit("Full training needs a GPU. Enable the accelerator (Session options) - not starting CPU training.")
DEVICE = 0 if ENV["cuda_available"] else "cpu"
'''))

cells.append(md("## B. Dataset access"))
cells.append(code('''
def find_dataset():
    if DATASET_DIR:
        return DATASET_DIR
    for root in ("/kaggle/input", "."):
        for yaml_path in glob.glob(os.path.join(root, "**", "data.yaml"), recursive=True):
            d = os.path.dirname(yaml_path)
            if os.path.isdir(os.path.join(d, "images", "train")):
                return d
    return ""

SRC = find_dataset()
assert SRC and os.path.isdir(os.path.join(SRC, "images", "train")), (
    "Prepared dataset not found. Add your pio-detection-prepared dataset as a notebook input (see the set-up steps), "
    "or set PIO_DATASET_DIR.")
print("dataset mounted at:", SRC)
print(sorted(os.listdir(SRC)))
'''))

cells.append(md("## C. Dataset verification (must pass before any training)"))
cells.append(code('''
import csv, collections

def list_ids(folder, exts):
    return {os.path.splitext(f)[0] for f in os.listdir(folder) if f.lower().endswith(exts)} if os.path.isdir(folder) else set()

problems, summary = [], {}
for split in ("train", "val", "test"):
    imgs = list_ids(os.path.join(SRC, "images", split), (".jpg", ".jpeg", ".png"))
    labs = list_ids(os.path.join(SRC, "labels", split), (".txt",))
    if imgs - labs: problems.append(f"{split}: {len(imgs - labs)} images without labels")
    if labs - imgs: problems.append(f"{split}: {len(labs - imgs)} labels without images")
    n_boxes, bad = 0, 0
    for stem in sorted(imgs & labs):
        for line in open(os.path.join(SRC, "labels", split, stem + ".txt")):
            parts = line.split()
            if not parts: continue
            ok = len(parts) == 5 and parts[0] == "0"
            if ok:
                x, y, w, h = map(float, parts[1:])
                ok = 0 <= x <= 1 and 0 <= y <= 1 and 0 < w <= 1 and 0 < h <= 1
            bad += (not ok); n_boxes += ok
    if bad: problems.append(f"{split}: {bad} invalid label rows")
    summary[split] = {"images": len(imgs), "labels": len(labs), "boxes": n_boxes}
print(json.dumps(summary, indent=2))

# leakage guard, re-checked on the uploaded copy: a source photo must live in exactly one split
manifest = os.path.join(SRC, "manifest.csv")
if os.path.exists(manifest):
    where = collections.defaultdict(set)
    for r in csv.DictReader(open(manifest, encoding="utf-8")):
        where[r["source"]].add(r["split"])
    leaked = [s for s, v in where.items() if len(v) > 1]
    if leaked: problems.append(f"{len(leaked)} source images appear in several splits, e.g. {leaked[:3]}")
    print("sources checked for split isolation:", len(where))
else:
    problems.append("manifest.csv missing: split isolation cannot be verified")
assert summary["train"]["images"] > 0 and summary["val"]["images"] > 0, "empty train or val split"
assert not problems, "DATASET PROBLEMS:\\n" + "\\n".join(problems)
print("dataset verification passed")

# A yaml with the ACTUAL mount path (the shipped one is path-relative so it works anywhere; this one makes Kaggle explicit).
DATA_YAML = os.path.join(WORKDIR, "data_runtime.yaml")
open(DATA_YAML, "w").write(f"path: {SRC}\\ntrain: images/train\\nval: images/val\\nnc: 1\\nnames:\\n  0: chicken\\n")
'''))

cells.append(md("""
## D. Model selection
`BASE_WEIGHTS` defaults to **yolov8n.pt** (COCO-pretrained YOLOv8 Nano). That is the architecture the production detector already uses
(`models/chicken_counter.pt`: YOLOv8n, 3.0 M parameters, 1 class, 640 px, fine-tuned from `yolov8n.pt`), so the exported ONNX has the same
input `(1,3,640,640)` and output `(1,5,8400)` and needs **no** change to the server's decoding. YOLOv10 (the PIO paper's model) was **not** chosen:
it exports an end-to-end `(1,300,6)` output with its own post-processing and would need a different adapter for no proven accuracy benefit.
Licence note: Ultralytics code and weights are AGPL-3.0; see `docs/PIO_MODEL_CARD.md`.
"""))
cells.append(code('''
from ultralytics import YOLO
model = YOLO(BASE_WEIGHTS)
print("base weights:", BASE_WEIGHTS, "| parameters:", sum(p.numel() for p in model.model.parameters()))
'''))

cells.append(md("## E. Smoke training (always run first)"))
cells.append(code('''
def train_kwargs(smoke):
    keys = ["imgsz", "epochs", "patience", "batch", "seed", "deterministic", "amp", "workers", "optimizer", "cos_lr", "close_mosaic",
            "save_period", "single_cls", "hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale", "shear", "perspective",
            "flipud", "fliplr", "mosaic", "mixup", "copy_paste"]
    kw = {k: CONFIG[k] for k in keys}
    if smoke:
        kw.update(CONFIG["smoke"])
        kw.update(save_period=-1, patience=0, close_mosaic=0)
    kw.update(data=DATA_YAML, device=DEVICE, project=os.path.join(WORKDIR, "runs"), exist_ok=True, plots=False)
    if DEVICE == "cpu": kw.update(amp=False)
    return kw

if RUN_MODE == "smoke":
    t0 = time.time()
    smoke = YOLO(BASE_WEIGHTS).train(name="smoke", **train_kwargs(True))
    print("SMOKE TRAINING FINISHED in %.0fs. This proves the plumbing only; it is NOT a candidate model." % (time.time() - t0))
'''))

cells.append(md("## F. Full training"))
cells.append(code('''
TRAIN_SECONDS = None
if RUN_MODE == "full":
    run_dir = os.path.join(WORKDIR, "runs", CONFIG["run_name"])
    t0 = time.time()
    if RESUME and os.path.exists(os.path.join(run_dir, "weights", "last.pt")):
        YOLO(os.path.join(run_dir, "weights", "last.pt")).train(resume=True)
    else:
        YOLO(BASE_WEIGHTS).train(name=CONFIG["run_name"], **train_kwargs(False))
    TRAIN_SECONDS = round(time.time() - t0)
    print("training seconds:", TRAIN_SECONDS)
'''))

cells.append(md("## G. Validation of the best checkpoint (val split only)"))
cells.append(code('''
RUN_NAME = CONFIG["run_name"] if RUN_MODE == "full" else "smoke"
RUN_DIR = os.path.join(WORKDIR, "runs", RUN_NAME)
BEST = os.path.join(RUN_DIR, "weights", "best.pt")
assert os.path.exists(BEST), "no best.pt: training did not finish"
best = YOLO(BEST)
v = best.val(data=DATA_YAML, split="val", imgsz=CONFIG["imgsz"], device=DEVICE, plots=False, conf=0.001, iou=0.6)
METRICS = {"split": "val", "precision": float(v.box.mp), "recall": float(v.box.mr), "mAP50": float(v.box.map50), "mAP50_95": float(v.box.map)}
print(json.dumps(METRICS, indent=2))
# NOTE: Ultralytics' own mAP is for orientation. The comparison with the production detector uses scripts/evaluate_pio_detector.py
# (the server's own inference + counting metrics) on your laptop.
assert not RUN_FINAL_TEST, "The test split must not be used in this notebook."
'''))

cells.append(md("## H. Export to ONNX and verify the contract"))
cells.append(code('''
import numpy as np, onnxruntime as ort
exp = CONFIG["export"]
onnx_path = best.export(format=exp["format"], imgsz=CONFIG["imgsz"], opset=exp["opset"], simplify=exp["simplify"],
                        dynamic=exp["dynamic"], nms=exp["nms"], half=exp["half"], device="cpu" if DEVICE == "cpu" else DEVICE)
sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
inp, out = sess.get_inputs()[0], sess.get_outputs()[0]
CONTRACT = {"input_name": inp.name, "input_shape": inp.shape, "input_type": inp.type, "output_name": out.name, "output_shape": out.shape}
print(json.dumps(CONTRACT, indent=2))
assert list(inp.shape) == [1, 3, CONFIG["imgsz"], CONFIG["imgsz"]], "unexpected input shape"
assert list(out.shape) == [1, 5, 8400], "unexpected output shape: the server decoder expects (1, 5, 8400); tell the maintainer before deploying"

# PyTorch vs ONNX parity on identical validation images (same letterboxed tensor path is NOT assumed: each uses its own pipeline)
val_imgs = sorted(glob.glob(os.path.join(SRC, "images", "val", "*.jpg")))[: CONFIG["parity_images"]]
PARITY = []
for p in val_imgs:
    pt = best.predict(p, imgsz=CONFIG["imgsz"], conf=0.5, iou=0.5, device=DEVICE, verbose=False)[0].boxes
    on = YOLO(onnx_path, task="detect").predict(p, imgsz=CONFIG["imgsz"], conf=0.5, iou=0.5, device="cpu", verbose=False)[0].boxes
    PARITY.append({"image": os.path.basename(p), "pytorch": int(len(pt)), "onnx": int(len(on))})
same = sum(r["pytorch"] == r["onnx"] for r in PARITY)
print(f"count parity PyTorch vs ONNX: {same}/{len(PARITY)} images identical")
'''))

cells.append(md("## I. Package the artifacts"))
cells.append(code('''
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

NAME = CONFIG["run_name"]
OUT = os.path.join(WORKDIR, NAME + "_artifacts")
os.makedirs(OUT, exist_ok=True)
files = {NAME + ".pt": BEST, NAME + ".onnx": onnx_path}
last = os.path.join(RUN_DIR, "weights", "last.pt")
if os.path.exists(last): files[NAME + "_last_resumable.pt"] = last
for dst, src in files.items(): shutil.copyfile(src, os.path.join(OUT, dst))
for extra in ("results.csv", "args.yaml"):
    if os.path.exists(os.path.join(RUN_DIR, extra)): shutil.copyfile(os.path.join(RUN_DIR, extra), os.path.join(OUT, extra))
prep_report = os.path.join(SRC, "preparation_report.json")
if os.path.exists(prep_report): shutil.copyfile(prep_report, os.path.join(OUT, "preparation_report.json"))

import csv as _csv
epochs_done = None
if os.path.exists(os.path.join(RUN_DIR, "results.csv")):
    epochs_done = sum(1 for _ in _csv.reader(open(os.path.join(RUN_DIR, "results.csv")))) - 1

META = {
    "name": NAME, "version": "v1", "run_mode": RUN_MODE,
    "status": "SMOKE ONLY - not a candidate" if RUN_MODE == "smoke" else "trained, NOT yet evaluated against the production detector",
    "architecture": "YOLOv8n (Ultralytics)", "base_weights": BASE_WEIGHTS, "classes": {"0": "chicken"}, "task": "detect",
    "input": {"size": CONFIG["imgsz"], "layout": "NCHW float32 0-1 RGB, letterbox pad 114"},
    "output_contract": CONTRACT, "export": CONFIG["export"],
    "training": {k: CONFIG[k] for k in ("imgsz", "epochs", "patience", "batch", "seed", "deterministic", "amp", "optimizer")},
    "augmentation": {k: CONFIG[k] for k in ("hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale", "shear", "perspective", "flipud", "fliplr", "mosaic", "mixup")},
    "epochs_completed": epochs_done, "training_seconds": TRAIN_SECONDS, "environment": ENV,
    "dataset": {"prepared_from": "PIO (Zenodo 16686320)", "summary": summary, "manifest_sha256": sha(manifest) if os.path.exists(manifest) else None},
    "validation_metrics_val_split": METRICS, "pytorch_onnx_count_parity": {"identical": same, "checked": len(PARITY)},
    "artifact_sha256": {n: sha(os.path.join(OUT, n)) for n in files},
    "licence_note": "Ultralytics YOLOv8 is AGPL-3.0; PIO dataset terms: see docs/PIO_MODEL_CARD.md",
}
json.dump(META, open(os.path.join(OUT, NAME + "_metadata.json"), "w"), indent=2)
zip_path = shutil.make_archive(OUT, "zip", OUT)
print("artifacts:", sorted(os.listdir(OUT)))
print("download:", zip_path)
'''))

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}

with open(os.path.join(HERE, "train_pio_yolo.ipynb"), "w", encoding="utf-8") as fh:
    json.dump(nb, fh, indent=1)

yaml_lines = ["# Generated by build_notebook.py. Same values as the CONFIG cell of train_pio_yolo.ipynb.\n"]
for k, v in CONFIG.items():
    if isinstance(v, dict):
        yaml_lines.append(f"{k}:\n" + "".join(f"  {a}: {json.dumps(b)}\n" for a, b in v.items()))
    else:
        yaml_lines.append(f"{k}: {json.dumps(v)}\n")
open(os.path.join(HERE, "training_config.yaml"), "w", encoding="utf-8").write("".join(yaml_lines))
open(os.path.join(HERE, "requirements-training.txt"), "w", encoding="utf-8").write(REQUIREMENTS)
print("wrote notebook, training_config.yaml, requirements-training.txt")
