"""Builds train_poultryscan_mixed_v2.ipynb, training_config.yaml and requirements-training.txt from ONE source of truth (this file).

    python training/pio_v2/build_notebook.py

The notebook is self-contained (uploadable to Kaggle). It never starts by itself: you choose RUN_MODE.
  smoke - tiny run proving data / config / callback / export plumbing (also testable on a laptop CPU)
  pilot - short, equal-settings comparison of starting checkpoints (init A vs init B), see PIO_V2_TRAINING_GUIDE.md
  full  - the real run with the config you picked from the pilots
Nothing here is a trained model: it only produces one when you run it.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CONFIG = {
    "run_name": "poultryscan_mixed_v2",
    "inits": {                                   # selectable starting checkpoints (upload the .pt files as a private Kaggle dataset or notebook input)
        "A_existing": "chicken_counter.pt",      # production detector's weights: already a chicken detector, training data not documented
        "B_pio_v1": "poultryscan_pio_yolo_v1.pt",  # V1 fine-tune: strong on overhead PIO, rejected for the product domain
        "C_coco": "yolov8n.pt",                   # COCO reference only: not recommended as the main start
    },
    "init": "A_existing",
    "imgsz": 640,
    "epochs": 60, "patience": 20, "batch": 16, "seed": 0, "deterministic": True, "amp": True, "workers": 2,
    "optimizer": "AdamW", "lr0": 0.0005, "lrf": 0.1, "cos_lr": True, "warmup_epochs": 2, "weight_decay": 0.0005,
    "freeze": 10,                                 # stage 1: freeze the first 10 backbone layers for `freeze_epochs`, then train everything (stage 2)
    "freeze_epochs": 10,
    "close_mosaic": 10, "save_period": 5, "single_cls": True,
    # augmentation (see docs/PIO_V2_TRAINING_GUIDE.md section "augmentation study"): side-view smartphone realism, no vertical flip, no rotation beyond a few degrees
    "hsv_h": 0.015, "hsv_s": 0.5, "hsv_v": 0.35, "degrees": 3.0, "translate": 0.1, "scale": 0.5, "shear": 0.0, "perspective": 0.0005,
    "flipud": 0.0, "fliplr": 0.5, "mosaic": 0.7, "mixup": 0.0, "copy_paste": 0.0, "erasing": 0.2,
    "smoke": {"epochs": 2, "fraction": 0.02, "imgsz": 640, "batch": 4, "workers": 0, "freeze_epochs": 1},
    "pilot": {"epochs": 15, "patience": 0, "freeze_epochs": 3, "close_mosaic": 3},
    "export": {"format": "onnx", "opset": 17, "simplify": False, "dynamic": False, "nms": False, "half": False},
    "resume_snapshot_every_epochs": 1,
    "parity_images": 20,
    "selection_rule_file": "selection_rule.yaml",
}

REQUIREMENTS = """# Training environment ONLY (Kaggle / a GPU machine). Never install these into the production backend.
# Kaggle already ships a CUDA build of torch/torchvision: do NOT pin or reinstall them there.
ultralytics==8.4.87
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
# PoultryScan V2 - mixed-domain chicken detector (YOLOv8n, single class)

**Status: a runnable recipe, not a trained model.** Nothing starts until you run a cell. Read `docs/PIO_V2_TRAINING_GUIDE.md` first.

Modes (`PIO_RUN_MODE`): `smoke` (plumbing, minutes) -> `pilot` (equal-settings comparison of starting checkpoints) -> `full`.

Data you upload (PRIVATE Kaggle dataset): the output of `scripts/prepare_mixed_v2_dataset.py` (`images/`, `labels/`, `train.txt`, `val_selection.txt`,
`val_domain_*.txt`, `data.yaml`, `manifest.csv`, `preparation_report.json`) **and** the starting checkpoints you want to compare. Never upload the raw
datasets, private farm photographs you are not licensed to share, or credentials. The `test` split and the smartphone benchmark TEST split are never used here.
"""))
cells.append(md("## Settings"))
cells.append(code('''
import os, json, sys, time, platform, glob, hashlib, shutil, subprocess, csv, collections, random

CONFIG = json.loads(r"""%s""")

RUN_MODE = os.environ.get("PIO_RUN_MODE", "smoke")                  # smoke | pilot | full
INIT = os.environ.get("PIO_INIT", CONFIG["init"])                    # key of CONFIG["inits"], or a path to a .pt
RESUME = os.environ.get("PIO_RESUME", "0") == "1"                    # continue an interrupted run from the optimizer-bearing snapshot
ALLOW_CPU_TRAINING = os.environ.get("PIO_ALLOW_CPU", "0") == "1"     # laptop smoke tests only
WORKDIR = os.environ.get("PIO_WORKDIR", "/kaggle/working" if os.path.isdir("/kaggle/working") else os.path.abspath("pio_v2_work"))
DATASET_DIR = os.environ.get("PIO_DATASET_DIR", "")
WEIGHTS_DIR = os.environ.get("PIO_WEIGHTS_DIR", "")                  # folder with the starting checkpoints (auto-detected under /kaggle/input)
SEED = int(os.environ.get("PIO_SEED", CONFIG["seed"]))
assert RUN_MODE in ("smoke", "pilot", "full"), RUN_MODE
os.makedirs(WORKDIR, exist_ok=True)
RUN_TAG = f"{CONFIG['run_name']}_{RUN_MODE}_{INIT if INIT in CONFIG['inits'] else 'custom'}_s{SEED}"
print("RUN_MODE =", RUN_MODE, "| INIT =", INIT, "| SEED =", SEED, "| RESUME =", RESUME, "| TAG =", RUN_TAG)
''' % json.dumps(CONFIG, indent=2)))

cells.append(md("## A. Environment and GPU verification"))
cells.append(code('''
import importlib
def pkg(name):
    try: return importlib.import_module(name).__version__
    except Exception as e: return f"NOT INSTALLED ({type(e).__name__})"
if pkg("ultralytics").startswith("NOT"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "ultralytics==8.4.87", "onnx", "onnxruntime"], check=False)
import torch
ENV = {"python": platform.python_version(), "torch": torch.__version__, "cuda_available": torch.cuda.is_available(), "cuda": torch.version.cuda,
       "ultralytics": pkg("ultralytics"), "onnx": pkg("onnx"), "onnxruntime": pkg("onnxruntime"),
       "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
       "gpu_memory_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1) if torch.cuda.is_available() else None,
       "free_disk_gb": round(shutil.disk_usage(WORKDIR).free / 1e9, 1)}
print(json.dumps(ENV, indent=2))
if RUN_MODE in ("pilot", "full") and not ENV["cuda_available"] and not ALLOW_CPU_TRAINING:
    raise SystemExit("pilot/full need a GPU. Enable the accelerator in Session options. Not starting CPU training.")
DEVICE = 0 if ENV["cuda_available"] else "cpu"
random.seed(SEED); torch.manual_seed(SEED)
'''))

cells.append(md("## B. Dataset and checkpoint access"))
cells.append(code('''
def find_dataset():
    if DATASET_DIR: return DATASET_DIR
    for root in ("/kaggle/input", "."):
        for yp in glob.glob(os.path.join(root, "**", "data.yaml"), recursive=True):
            d = os.path.dirname(yp)
            if os.path.isdir(os.path.join(d, "images", "train")) and os.path.exists(os.path.join(d, "train.txt")): return d
    return ""
SRC = find_dataset()
assert SRC, "Mixed V2 dataset not found: add your private dataset as a notebook input (see the guide) or set PIO_DATASET_DIR."
print("dataset:", SRC, sorted(os.listdir(SRC)))

def find_weights(name):
    if os.path.isabs(name) and os.path.exists(name): return name
    for root in filter(None, [WEIGHTS_DIR, SRC, "/kaggle/input", "."]):
        hits = glob.glob(os.path.join(root, "**", os.path.basename(name)), recursive=True)
        if hits: return hits[0]
    return ""
INIT_FILE = CONFIG["inits"].get(INIT, INIT)
INIT_PATH = find_weights(INIT_FILE)
if not INIT_PATH and INIT_FILE == "yolov8n.pt": INIT_PATH = "yolov8n.pt"      # Ultralytics downloads it (needs Internet)
assert INIT_PATH, f"starting checkpoint {INIT_FILE!r} not found. Upload it as part of a PRIVATE dataset and set PIO_WEIGHTS_DIR."
print("starting checkpoint:", INIT, "->", INIT_PATH)
'''))

cells.append(md("## C. Dataset verification (must pass before any training)"))
cells.append(code('''
problems = []
rows = list(csv.DictReader(open(os.path.join(SRC, "manifest.csv"), encoding="utf-8")))
by_split = collections.Counter(r["split"] for r in rows)
dom = collections.Counter((r["split"], r["domain"]) for r in rows)
groups = collections.defaultdict(set)
for r in rows:
    groups[r["group"]].add(r["split"])
    if r["verification"] not in ("human_verified", "source_curated"): problems.append(f"{r['file']}: verification {r['verification']}")
    lab = os.path.join(SRC, "labels", r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
    if not os.path.exists(os.path.join(SRC, r["file"])) or not os.path.exists(lab): problems.append(f"missing file/label for {r['file']}")
    else:
        for line in open(lab):
            p = line.split()
            if p and not (len(p) == 5 and p[0] == "0" and all(0 <= float(v) <= 1 for v in p[1:])): problems.append(f"bad label row in {lab}"); break
leaked = [g for g, s in groups.items() if len(s) > 1]
if leaked: problems.append(f"{len(leaked)} source groups span several splits, e.g. {leaked[:3]}")
tr = [ln.strip() for ln in open(os.path.join(SRC, "train.txt")) if ln.strip()]
split_of = {"./" + r["file"]: r["split"] for r in rows}
bad_tr = [t for t in set(tr) if split_of.get(t) != "train"]
if bad_tr: problems.append(f"{len(bad_tr)} lines of train.txt are not train images")
print(json.dumps({"images_by_split": by_split, "images_by_split_domain": {f"{a}/{b}": n for (a, b), n in sorted(dom.items())},
                  "train_lines_with_repeats": len(tr), "unique_train_images": len(set(tr))}, indent=2, default=dict))
assert by_split["train"] > 0 and by_split["val"] > 0
assert not problems, "DATASET PROBLEMS:\\n" + "\\n".join(problems[:20])
print("dataset verification passed")
DATA_YAML = os.path.join(WORKDIR, "data_runtime.yaml")
open(DATA_YAML, "w").write(f"path: {SRC}\\ntrain: train.txt\\nval: val_selection.txt\\nnc: 1\\nnames:\\n  0: chicken\\n")
'''))

cells.append(md("""
## D. Checkpoint compatibility
Loads the chosen starting checkpoint and checks it is a single-class YOLOv8n detector with the expected head, so a wrong file fails here and not mid-training.
"""))
cells.append(code('''
from ultralytics import YOLO
probe = YOLO(INIT_PATH)
names = probe.names
n_params = sum(p.numel() for p in probe.model.parameters())
print("classes:", names, "| parameters:", n_params, "| task:", probe.task)
assert probe.task == "detect"
assert n_params < 4_000_000, "not a nano-sized model: the production server (about 512 MB) is sized for YOLOv8n"
if INIT != "C_coco":
    assert len(names) == 1, f"expected a single-class chicken checkpoint, got {names}"
del probe
'''))

cells.append(md("""
## E. Training with a genuine resumable snapshot
Ultralytics **strips the optimizer** from `last.pt` when training ends, so a finished `last.pt` cannot be resumed. The callback below copies the in-training
checkpoint (model + EMA + optimizer + epoch + args) to `resume_snapshot.pt` **before** that happens, every epoch. `RESUME=1` loads it.
Two-stage schedule: stage 1 freezes the first `freeze` layers for `freeze_epochs`, stage 2 trains everything at the same learning rate schedule restart-free via resume of the same run.
"""))
cells.append(code('''
def mode_cfg():
    c = dict(CONFIG)
    if RUN_MODE in ("smoke", "pilot"): c.update(CONFIG[RUN_MODE])
    return c

def train_kwargs(stage_freeze):
    c = mode_cfg()
    keys = ["imgsz","epochs","patience","batch","workers","optimizer","lr0","lrf","cos_lr","warmup_epochs","weight_decay","close_mosaic","save_period","single_cls",
            "hsv_h","hsv_s","hsv_v","degrees","translate","scale","shear","perspective","flipud","fliplr","mosaic","mixup","copy_paste","erasing","deterministic","amp"]
    kw = {k: c[k] for k in keys}
    kw.update(seed=SEED, data=DATA_YAML, device=DEVICE, project=os.path.join(WORKDIR, "runs"), name=RUN_TAG, exist_ok=True, plots=False, freeze=stage_freeze)
    if "fraction" in c: kw["fraction"] = c["fraction"]
    if "batch" in CONFIG["smoke"] and RUN_MODE == "smoke": kw["batch"] = CONFIG["smoke"]["batch"]
    if RUN_MODE == "smoke": kw.update(save_period=-1, patience=0, close_mosaic=0)
    if DEVICE == "cpu": kw["amp"] = False
    return kw

RUN_DIR = os.path.join(WORKDIR, "runs", RUN_TAG)
SNAP = os.path.join(WORKDIR, RUN_TAG + "_resume_snapshot.pt")

def snapshot_callback(trainer):
    """on_model_save: runs after Ultralytics writes weights/last.pt (still containing the optimizer). Copy it before final stripping."""
    every = CONFIG["resume_snapshot_every_epochs"]
    if (trainer.epoch + 1) % every == 0 and trainer.last.exists():
        shutil.copyfile(trainer.last, SNAP + ".tmp"); os.replace(SNAP + ".tmp", SNAP)       # atomic: an interrupted copy never corrupts the snapshot
        print(f"[snapshot] epoch {trainer.epoch + 1} -> {SNAP}")

def verify_snapshot(path):
    ck = torch.load(path, map_location="cpu", weights_only=False)
    ok = ck.get("optimizer") is not None and ck.get("train_args") is not None and ck.get("epoch", -1) >= 0
    return ok, {"epoch": ck.get("epoch"), "has_optimizer": ck.get("optimizer") is not None, "has_train_args": ck.get("train_args") is not None}

c = mode_cfg()
TRAIN_SECONDS = None
t0 = time.time()
if RESUME:
    assert os.path.exists(SNAP), f"no snapshot at {SNAP}. Upload it and place it there (see the guide)."
    ok, info = verify_snapshot(SNAP); print("snapshot check:", info); assert ok, "snapshot lacks optimizer state: it cannot be resumed"
    m = YOLO(SNAP); m.add_callback("on_model_save", snapshot_callback); m.train(resume=True)
else:
    # stage 1: frozen backbone (head adapts to the mixed domain first, limiting forgetting), then stage 2: everything trainable, same weights
    s1_epochs = min(c["freeze_epochs"], c["epochs"])
    if s1_epochs > 0 and CONFIG["freeze"] > 0:
        kw1 = train_kwargs(CONFIG["freeze"]); kw1.update(epochs=s1_epochs, patience=0, close_mosaic=0, name=RUN_TAG + "_stage1")
        m1 = YOLO(INIT_PATH); m1.train(**kw1)
        stage2_start = os.path.join(WORKDIR, "runs", RUN_TAG + "_stage1", "weights", "last.pt")
    else:
        stage2_start = INIT_PATH
    kw2 = train_kwargs(0); kw2.update(epochs=max(1, c["epochs"] - (s1_epochs if CONFIG["freeze"] > 0 else 0)))
    m2 = YOLO(stage2_start); m2.add_callback("on_model_save", snapshot_callback); m2.train(**kw2)
TRAIN_SECONDS = round(time.time() - t0)
print("training seconds:", TRAIN_SECONDS)
if os.path.exists(SNAP): print("final snapshot check:", verify_snapshot(SNAP))
'''))

cells.append(md("## F. Domain-aware validation of the best checkpoint (validation lists only)"))
cells.append(code('''
BEST = os.path.join(RUN_DIR, "weights", "best.pt")
assert os.path.exists(BEST), "no best.pt: training did not finish"
best = YOLO(BEST)
def val_on(list_name):
    path = os.path.join(SRC, list_name)
    if not os.path.exists(path): return None
    y = os.path.join(WORKDIR, "val_" + list_name.replace(".txt", ".yaml"))
    open(y, "w").write(f"path: {SRC}\\ntrain: train.txt\\nval: {list_name}\\nnc: 1\\nnames:\\n  0: chicken\\n")
    v = best.val(data=y, imgsz=CONFIG["imgsz"], device=DEVICE, plots=False, conf=0.001, iou=0.6)
    return {"precision": float(v.box.mp), "recall": float(v.box.mr), "mAP50": float(v.box.map50), "mAP50_95": float(v.box.map)}
METRICS = {n: val_on(f) for n, f in (("selection_mix", "val_selection.txt"), ("A_pio", "val_domain_A.txt"), ("B_side", "val_domain_B.txt"), ("C_app", "val_domain_C.txt"))}
print(json.dumps(METRICS, indent=2))
# Ultralytics mAP is orientation only. Selection follows training/pio_v2/selection_rule.yaml and is applied on the laptop with scripts/compare_models_v2.py.
'''))

cells.append(md("## G. ONNX export and contract check"))
cells.append(code('''
import numpy as np, onnxruntime as ort
ex = CONFIG["export"]
onnx_path = best.export(format=ex["format"], imgsz=CONFIG["imgsz"], opset=ex["opset"], simplify=ex["simplify"], dynamic=ex["dynamic"], nms=ex["nms"], half=ex["half"],
                        device="cpu" if DEVICE == "cpu" else DEVICE)
sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
i0, o0 = sess.get_inputs()[0], sess.get_outputs()[0]
CONTRACT = {"input_shape": i0.shape, "input_type": i0.type, "output_shape": o0.shape}
print(json.dumps(CONTRACT))
assert list(i0.shape) == [1, 3, CONFIG["imgsz"], CONFIG["imgsz"]] and list(o0.shape) == [1, 5, 8400], "ONNX contract differs from the production decoder: do not deploy"
vimgs = sorted(glob.glob(os.path.join(SRC, "images", "val", "*.jpg")))[: CONFIG["parity_images"]]
PARITY = []
for p in vimgs:
    a = best.predict(p, imgsz=CONFIG["imgsz"], conf=0.25, iou=0.5, device=DEVICE, verbose=False)[0].boxes
    b = YOLO(onnx_path, task="detect").predict(p, imgsz=CONFIG["imgsz"], conf=0.25, iou=0.5, device="cpu", verbose=False)[0].boxes
    PARITY.append(int(len(a) == len(b)))
print(f"PyTorch vs ONNX identical counts on {sum(PARITY)}/{len(PARITY)} validation images (the strict check runs on the laptop: scripts/verify_onnx_parity.py)")
'''))

cells.append(md("## H. Package artifacts (preserves the resumable snapshot and the intermediate checkpoints)"))
cells.append(code('''
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    return h.hexdigest()
OUT = os.path.join(WORKDIR, RUN_TAG + "_artifacts"); os.makedirs(OUT, exist_ok=True)
files = {RUN_TAG + ".pt": BEST, RUN_TAG + ".onnx": onnx_path}
if os.path.exists(SNAP): files[RUN_TAG + "_resume_snapshot.pt"] = SNAP
for ep in sorted(glob.glob(os.path.join(RUN_DIR, "weights", "epoch*.pt")))[-3:]: files[RUN_TAG + "_" + os.path.basename(ep)] = ep
for dst, src in files.items(): shutil.copyfile(src, os.path.join(OUT, dst))
for extra in ("results.csv", "args.yaml"):
    if os.path.exists(os.path.join(RUN_DIR, extra)): shutil.copyfile(os.path.join(RUN_DIR, extra), os.path.join(OUT, extra))
for extra in ("preparation_report.json", "manifest.csv"):
    if os.path.exists(os.path.join(SRC, extra)): shutil.copyfile(os.path.join(SRC, extra), os.path.join(OUT, extra))
META = {"name": RUN_TAG, "version": "v2", "run_mode": RUN_MODE, "init": INIT, "init_file": os.path.basename(INIT_PATH), "init_sha256": sha(INIT_PATH) if os.path.exists(INIT_PATH) else None,
        "status": "SMOKE ONLY - not a candidate" if RUN_MODE == "smoke" else ("PILOT - for choosing a configuration, not a candidate" if RUN_MODE == "pilot" else "trained, NOT evaluated or approved"),
        "seed": SEED, "config": {k: v for k, v in CONFIG.items() if k not in ("inits",)}, "environment": ENV, "training_seconds": TRAIN_SECONDS,
        "dataset": {"images_by_split_domain": {f"{a}/{b}": n for (a, b), n in sorted(dom.items())}, "train_lines_with_repeats": len(tr), "unique_train_images": len(set(tr)),
                    "manifest_sha256": sha(os.path.join(SRC, "manifest.csv"))},
        "ultralytics_validation_val_lists": METRICS, "onnx_contract": CONTRACT, "pytorch_onnx_identical_counts": {"identical": sum(PARITY), "checked": len(PARITY)},
        "artifact_sha256": {n: sha(os.path.join(OUT, n)) for n in files},
        "selection_rule": "training/pio_v2/selection_rule.yaml (apply with scripts/compare_models_v2.py on the laptop)",
        "licence_note": "Ultralytics YOLOv8 is AGPL-3.0; see docs/PIO_V2_TRAINING_GUIDE.md for the unresolved legal review"}
json.dump(META, open(os.path.join(OUT, RUN_TAG + "_metadata.json"), "w"), indent=2, default=str)
zip_path = shutil.make_archive(OUT, "zip", OUT)
print("artifacts:", sorted(os.listdir(OUT))); print("download:", zip_path)
'''))

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
with open(os.path.join(HERE, "train_poultryscan_mixed_v2.ipynb"), "w", encoding="utf-8") as fh:
    json.dump(nb, fh, indent=1)

lines = ["# Generated by build_notebook.py. Same values as the Settings cell of train_poultryscan_mixed_v2.ipynb.\n"]
for k, v in CONFIG.items():
    if isinstance(v, dict):
        lines.append(f"{k}:\n" + "".join(f"  {a}: {json.dumps(b)}\n" for a, b in v.items()))
    else:
        lines.append(f"{k}: {json.dumps(v)}\n")
open(os.path.join(HERE, "training_config.yaml"), "w", encoding="utf-8").write("".join(lines))
open(os.path.join(HERE, "requirements-training.txt"), "w", encoding="utf-8").write(REQUIREMENTS)
print("wrote notebook, training_config.yaml, requirements-training.txt")
