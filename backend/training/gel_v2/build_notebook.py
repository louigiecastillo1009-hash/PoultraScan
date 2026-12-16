"""Builds train_gel_v2.ipynb, training_config.yaml and requirements-training.txt from ONE source of truth (this file).

    python training/gel_v2/build_notebook.py

The notebook is self-contained (uploadable to Kaggle) and never starts by itself. Choose GELV2_RUN_MODE:
  smoke   one epoch on a tiny fraction: proves data / GPU / training / validation / checkpoint / ONNX plumbing
  pilot   the REAL run (same run directory, same 50-epoch schedule) stopped after `pilot.epochs`; evaluates against the pre-registered pilot criteria
  full    continues the SAME run from the genuine optimizer snapshot (GELV2_RESUME=1) up to 50 epochs, early stopping and the GPU-hour budget apply
It touches only train / val lists: the held-out test lists in the dataset are never read here (tuning on them is impossible by construction).
Nothing here is a trained model: it only produces one when you run it.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

CONFIG = {
    "run_name": "poultryscan_gel_yolo_v2",
    "inits": {
        "C_coco": "yolov8n.pt",                    # PRIMARY: COCO-pretrained nano (no chicken-domain bias)
        "A_existing": "chicken_counter.pt",        # optional controlled comparison only (production detector's weights)
        "B_pio_v1": "poultryscan_pio_yolo_v1.pt",  # NOT recommended: documented overhead/PIO bias; stripped checkpoint
    },
    "init": "C_coco",
    "imgsz": 640,
    "epochs": 50, "patience": 12, "batch": 16, "seed": 42, "deterministic": True, "amp": True, "workers": 2,
    "pretrained": True, "save": True, "save_period": 5,
    "optimizer": "AdamW", "lr0": 0.001, "lrf": 0.02, "cos_lr": True, "warmup_epochs": 2, "weight_decay": 0.0005,
    "freeze": 0,
    "close_mosaic": 10, "single_cls": True,
    # moderate augmentation (docs/GEL_V2_TRAINING_GUIDE.md "Augmentation"): exposure/colour, scale, small rotation, mild perspective, horizontal flip, mosaic.
    # No vertical flip (smartphone scenes are not upside down); no mixup/copy-paste (unrealistic birds); `erasing` is a classification-only setting in Ultralytics.
    # Mild blur comes from Ultralytics' built-in Albumentations (p=0.01) when albumentations is installed: not configured here.
    "hsv_h": 0.015, "hsv_s": 0.5, "hsv_v": 0.4, "degrees": 5.0, "translate": 0.1, "scale": 0.5, "shear": 0.0, "perspective": 0.0005,
    "flipud": 0.0, "fliplr": 0.5, "mosaic": 0.8, "mixup": 0.0, "copy_paste": 0.0,
    "smoke": {"epochs": 1, "fraction": 0.03, "batch": 4, "workers": 0, "patience": 0, "close_mosaic": 0, "save_period": -1},
    "pilot": {"epochs": 8},                        # epochs run before pausing; the schedule still targets `epochs` (50) so `full` just continues it
    "budget": {"gpu_hours": 2.0, "stop_margin_epochs": 1.5},   # a resource constraint, not a target: stops gracefully when the NEXT epoch will not fit
    "export": {"format": "onnx", "opset": 17, "simplify": False, "dynamic": False, "nms": False, "half": False},
    "eval_fixed": {"conf": 0.35, "iou": 0.5, "match_iou": 0.5},    # fixed, pre-registered checkpoint-selection setting (NOT the deployment threshold)
    "parity_images": 20,
    "selection_rule_file": "selection_rule.yaml",
}

REQUIREMENTS = """# Training environment ONLY (Kaggle / a GPU machine). Never install these into the production backend.
# Kaggle already ships a CUDA build of torch/torchvision: do NOT pin or reinstall them there.
ultralytics==8.4.87
onnx>=1.16
onnxruntime>=1.18
pyyaml
matplotlib
opencv-python-headless
"""


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.strip("\n").splitlines(True)}


cells = []
cells.append(md("""
# PoultryScan GEL-assisted V2 (EXPERIMENTAL) - YOLOv8n, single class

**A runnable recipe, not a trained model.** Read `backend/docs/GEL_V2_TRAINING_GUIDE.md` first. The data is overhead / fixed-camera (GEL + PIO):
this run **cannot** demonstrate smartphone side-view performance.

Modes (`GELV2_RUN_MODE`): `smoke` -> `pilot` (stops after 8 epochs, keeps a genuine resumable snapshot) -> `full` with `GELV2_RESUME=1` (continues the same run).
Upload (PRIVATE Kaggle dataset): `poultryscan_gel_v2_prepared.zip` (Kaggle unzips it). Optionally `chicken_counter.pt` for the controlled init comparison.
Never upload raw datasets, private photographs you may not share, or credentials.
"""))
cells.append(md("## Settings"))
cells.append(code('''
import os, json, sys, time, platform, glob, hashlib, shutil, subprocess, csv, collections, random

CONFIG = json.loads(r"""__CONFIG__""")

RUN_MODE = os.environ.get("GELV2_RUN_MODE", "smoke")                   # smoke | pilot | full
INIT = os.environ.get("GELV2_INIT", CONFIG["init"])                    # key of CONFIG["inits"], or a path to a .pt
RESUME = os.environ.get("GELV2_RESUME", "0") == "1"                    # continue an interrupted/paused run from the optimizer-bearing snapshot
ALLOW_CPU = os.environ.get("GELV2_ALLOW_CPU", "0") == "1"              # laptop smoke tests only
WORKDIR = os.environ.get("GELV2_WORKDIR", "/kaggle/working" if os.path.isdir("/kaggle/working") else os.path.abspath("gel_v2_work"))
DATASET_DIR = os.environ.get("GELV2_DATASET_DIR", "")
WEIGHTS_DIR = os.environ.get("GELV2_WEIGHTS_DIR", "")
SEED = int(os.environ.get("GELV2_SEED", CONFIG["seed"]))
STOP_AFTER = int(os.environ.get("GELV2_STOP_AFTER_EPOCH", "0"))       # testing aid: pause after N epochs in ANY mode (used to prove resume)
SMOKE_EPOCHS = int(os.environ.get("GELV2_SMOKE_EPOCHS", CONFIG["smoke"]["epochs"]))
BUDGET_HOURS = float(os.environ.get("GELV2_BUDGET_HOURS", CONFIG["budget"]["gpu_hours"]))
assert RUN_MODE in ("smoke", "pilot", "full"), RUN_MODE
os.makedirs(WORKDIR, exist_ok=True)
INIT_KEY = INIT if INIT in CONFIG["inits"] else "custom"
# ONE run directory for pilot + full so full genuinely continues the pilot (no restart). Smoke is separate and disposable.
RUN_TAG = f"{CONFIG['run_name']}_{'smoke' if RUN_MODE == 'smoke' else 'main'}_{INIT_KEY}_s{SEED}"
ART_NAME = {"smoke": CONFIG["run_name"] + "_smoke", "pilot": CONFIG["run_name"] + "_pilot", "full": CONFIG["run_name"]}[RUN_MODE]
print("RUN_MODE =", RUN_MODE, "| INIT =", INIT, "| SEED =", SEED, "| RESUME =", RESUME, "| TAG =", RUN_TAG, "| budget h =", BUDGET_HOURS)
'''))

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
       "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None, "gpu_count": torch.cuda.device_count(),
       "gpu_memory_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1) if torch.cuda.is_available() else None,
       "free_disk_gb": round(shutil.disk_usage(WORKDIR).free / 1e9, 1)}
print(json.dumps(ENV, indent=2))
if ENV["ultralytics"] != "8.4.87": print("WARNING: tested with ultralytics 8.4.87; you have", ENV["ultralytics"], "- re-check resume and the ONNX contract.")
if RUN_MODE in ("pilot", "full") and not ENV["cuda_available"] and not ALLOW_CPU:
    raise SystemExit("pilot/full need a GPU. Enable the accelerator in Session options. Not starting CPU training.")
# Use ONE GPU: multi-GPU DDP would break the genuine-resume snapshot callback. (Kaggle T4 x2: device 0 only.)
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
assert SRC, "GEL V2 dataset not found: add your private dataset as a notebook input (see the guide) or set GELV2_DATASET_DIR."
print("dataset:", SRC, sorted(os.listdir(SRC)))

def find_weights(name):
    if os.path.isabs(name) and os.path.exists(name): return name
    for root in filter(None, [WEIGHTS_DIR, SRC, "/kaggle/input", "."]):
        hits = glob.glob(os.path.join(root, "**", os.path.basename(name)), recursive=True)
        if hits: return hits[0]
    return ""
INIT_FILE = CONFIG["inits"].get(INIT, INIT)
INIT_PATH = find_weights(INIT_FILE)
if not INIT_PATH and INIT_FILE == "yolov8n.pt": INIT_PATH = "yolov8n.pt"      # Ultralytics downloads the COCO checkpoint (needs Internet ON), or upload it
assert INIT_PATH or RESUME, f"starting checkpoint {INIT_FILE!r} not found. Upload it as part of a PRIVATE dataset and set GELV2_WEIGHTS_DIR."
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
    if r["split"].startswith("heldout") or r["split"] == "test": continue          # evaluation-only images are not read by this notebook
    if r["verification"] not in ("human_verified", "source_curated"): problems.append(f"{r['file']}: verification {r['verification']}")
for r in rows:
    if r["split"] not in ("train", "val"): continue
    lab = os.path.join(SRC, "labels", r["split"], os.path.splitext(os.path.basename(r["file"]))[0] + ".txt")
    if not os.path.exists(os.path.join(SRC, r["file"])) or not os.path.exists(lab): problems.append(f"missing file/label for {r['file']}"); continue
    n = 0
    for line in open(lab):
        p = line.split()
        if not p: continue
        n += 1
        if not (len(p) == 5 and p[0] == "0" and all(0 <= float(v) <= 1 for v in p[1:])): problems.append(f"bad label row in {lab}"); break
    if n != int(r["boxes"]): problems.append(f"{lab}: manifest says {r['boxes']} boxes, file has {n}")
leaked = [g for g, s in groups.items() if len(s) > 1 and s != {"heldout_dev", "heldout_test"}]
if leaked: problems.append(f"{len(leaked)} source groups span several splits, e.g. {leaked[:3]}")
shas = collections.defaultdict(set)
for r in rows:
    if r["kind"] in ("original", "photo", "heldout", "hard_negative", "negative_empty"): shas[r["sha256"]].add(r["split"])
if any(len(s) > 1 and s != {"heldout_dev", "heldout_test"} for s in shas.values()): problems.append("identical image bytes in more than one split")
tr = [ln.strip() for ln in open(os.path.join(SRC, "train.txt")) if ln.strip()]
va = [ln.strip() for ln in open(os.path.join(SRC, "val_selection.txt")) if ln.strip()]
split_of = {"./" + r["file"]: r["split"] for r in rows}
if [t for t in set(tr) if split_of.get(t) != "train"]: problems.append("train.txt contains non-train images")
if [t for t in set(va) if split_of.get(t) != "val"]: problems.append("val_selection.txt contains non-val images")
def bucket(n): return "0" if n == 0 else str(n) if n <= 6 else ">6"
dist = {s: dict(sorted(collections.Counter(bucket(int(r["boxes"])) for r in rows if r["split"] == s).items())) for s in ("train", "val")}
print(json.dumps({"images_by_split": by_split, "images_by_split_domain": {f"{a}/{b}": n for (a, b), n in sorted(dom.items())},
                  "train_images": len(tr), "val_images": len(va), "group_size_distribution": dist}, indent=2, default=dict))
assert by_split["train"] > 0 and by_split["val"] > 0
assert all(dist["train"].get(str(n), 0) >= 30 for n in range(1, 7)), "fewer than 30 training images for some 1-6 group size"
assert not problems, "DATASET PROBLEMS:\\n" + "\\n".join(problems[:20])
print("dataset verification passed")
DATA_YAML = os.path.join(WORKDIR, "data_runtime.yaml")
open(DATA_YAML, "w").write(f"path: {SRC}\\ntrain: train.txt\\nval: val_selection.txt\\nnc: 1\\nnames:\\n  0: chicken\\n")
'''))

cells.append(md("""
## D. Checkpoint compatibility
A wrong file must fail here and not mid-training: single-class chicken checkpoints must have one class, COCO may have 80; both must be nano-sized detectors.
"""))
cells.append(code('''
from ultralytics import YOLO
if INIT_PATH:
    probe = YOLO(INIT_PATH)
    names = probe.names
    n_params = sum(p.numel() for p in probe.model.parameters())
    print("classes:", len(names), "| parameters:", n_params, "| task:", probe.task)
    assert probe.task == "detect"
    assert n_params < 4_000_000, "not a nano-sized model: the production server (about 512 MB) is sized for YOLOv8n"
    if INIT != "C_coco": assert len(names) == 1, f"expected a single-class chicken checkpoint, got {names}"
    del probe
'''))

cells.append(md("""
## E. Training: one run, genuine resumable snapshot, GPU-hour budget
* Ultralytics **strips the optimizer** from `last.pt` when training ends, so a finished `last.pt` is NOT resumable. `snapshot_callback` copies the in-training
  checkpoint (model + EMA + optimizer + epoch + args) to `*_last_resumable.pt` after every epoch, **before** stripping, and `verify_snapshot` proves it.
* `pilot` stops after 8 epochs; `full` with `GELV2_RESUME=1` **resumes** that snapshot (same schedule, same run directory). Starting a NEW run from weights is fine-tuning, not resuming.
* The budget callback records every epoch's seconds (cumulative across sessions), prints whether the remaining epochs fit, and stops gracefully when the next epoch will not.
"""))
cells.append(code('''
def mode_cfg():
    c = dict(CONFIG)
    if RUN_MODE == "smoke": c.update(CONFIG["smoke"]); c["epochs"] = SMOKE_EPOCHS
    return c

c = mode_cfg()
KEYS = ["imgsz","epochs","patience","batch","workers","optimizer","lr0","lrf","cos_lr","warmup_epochs","weight_decay","close_mosaic","save_period","single_cls","freeze",
        "hsv_h","hsv_s","hsv_v","degrees","translate","scale","shear","perspective","flipud","fliplr","mosaic","mixup","copy_paste","deterministic","amp","pretrained","save"]
KW = {k: c[k] for k in KEYS}
KW.update(seed=SEED, data=DATA_YAML, device=DEVICE, project=os.path.join(WORKDIR, "runs"), name=RUN_TAG, exist_ok=True, plots=False)
if "fraction" in c: KW["fraction"] = c["fraction"]
if DEVICE == "cpu": KW["amp"] = False

RUN_DIR = os.path.join(WORKDIR, "runs", RUN_TAG)
SNAP = os.path.join(WORKDIR, ART_NAME.replace("_pilot", "") + "_last_resumable.pt") if RUN_MODE != "smoke" else os.path.join(WORKDIR, ART_NAME + "_last_resumable.pt")
BUDGET_FILE = os.path.join(WORKDIR, RUN_TAG + "_budget.json")
budget = json.load(open(BUDGET_FILE)) if os.path.exists(BUDGET_FILE) else {"epoch_seconds": {}, "sessions": []}
SESSION_T0 = time.time()
PRIOR_SECONDS = sum(budget["epoch_seconds"].values())          # from earlier sessions of this run (epochs are keyed by number)
LIMIT_SECONDS = BUDGET_HOURS * 3600
print(f"budget: {BUDGET_HOURS} h; already used by earlier sessions of this run: {PRIOR_SECONDS / 60:.1f} min")

def snapshot_callback(trainer):
    """on_model_save: after Ultralytics writes weights/last.pt (still containing the optimizer). Copy it before final stripping, atomically."""
    if trainer.last.exists():
        shutil.copyfile(trainer.last, SNAP + ".tmp"); os.replace(SNAP + ".tmp", SNAP)
        print(f"[snapshot] epoch {trainer.epoch + 1} -> {SNAP}")

_epoch_t = {"t": None}
def epoch_start_callback(trainer): _epoch_t["t"] = time.time()
def budget_callback(trainer):
    """on_fit_epoch_end (after validation, last.pt and the snapshot are written): time accounting, pilot/test pause, budget stop."""
    if _epoch_t["t"] is None: return          # Ultralytics' final_eval() re-fires this event once after training: not an epoch
    done = trainer.epoch + 1
    sec = time.time() - _epoch_t["t"]; _epoch_t["t"] = None
    budget["epoch_seconds"][str(done)] = round(sec, 1)
    used = sum(budget["epoch_seconds"].values())          # epochs are keyed by number, so a resumed session keeps counting
    left = LIMIT_SECONDS - used
    mean = sum(budget["epoch_seconds"].values()) / max(1, len(budget["epoch_seconds"]))
    remaining_epochs = trainer.epochs - done
    fits = remaining_epochs * mean <= left
    print(f"[budget] epoch {done}/{trainer.epochs}: {sec:.0f}s (mean {mean:.0f}s) | used {used / 60:.1f} min of {LIMIT_SECONDS / 60:.0f} | "
          f"{remaining_epochs} epochs left ~{remaining_epochs * mean / 60:.1f} min -> {'fits' if fits else 'DOES NOT fit; early stopping or the budget stop will end it earlier'}")
    json.dump(budget, open(BUDGET_FILE, "w"), indent=1)
    if STOP_AFTER and done >= STOP_AFTER and RUN_MODE != "full":
        print(f"[pause] stopping after epoch {done} (GELV2_STOP_AFTER_EPOCH); resume with GELV2_RESUME=1"); trainer.stop = True
    elif RUN_MODE == "pilot" and done >= CONFIG["pilot"]["epochs"] and not RESUME:
        print(f"[pause] pilot reached {done} epochs; the run is paused, NOT finished. Evaluate, then continue with mode=full + GELV2_RESUME=1"); trainer.stop = True
    elif left < CONFIG["budget"]["stop_margin_epochs"] * mean:
        print("[budget] remaining budget cannot fit another epoch: stopping gracefully (snapshot kept)"); trainer.stop = True

def verify_snapshot(path):
    ck = torch.load(path, map_location="cpu", weights_only=False)
    ok = ck.get("optimizer") is not None and ck.get("train_args") is not None and ck.get("epoch", -1) >= 0
    return ok, {"epoch": ck.get("epoch"), "has_optimizer": ck.get("optimizer") is not None, "has_train_args": ck.get("train_args") is not None,
                "has_ema": ck.get("ema") is not None}

def attach(m):
    m.add_callback("on_train_epoch_start", epoch_start_callback)
    m.add_callback("on_model_save", snapshot_callback)
    m.add_callback("on_fit_epoch_end", budget_callback)
    return m

t0 = time.time()
if RESUME:
    if not os.path.exists(SNAP):                                           # new Kaggle session: find the uploaded snapshot
        hits = glob.glob(os.path.join("/kaggle/input", "**", os.path.basename(SNAP)), recursive=True) + glob.glob(os.path.join(WORKDIR, "**", os.path.basename(SNAP)), recursive=True)
        assert hits, f"no resumable snapshot named {os.path.basename(SNAP)} found. Upload it as a dataset (see the guide)."
        shutil.copyfile(hits[0], SNAP)
    ok, info = verify_snapshot(SNAP); print("snapshot check:", info); assert ok, "snapshot lacks optimizer state: it cannot be resumed (start a new fine-tuning run instead)"
    m = attach(YOLO(SNAP)); m.train(resume=True)
else:
    if os.path.exists(RUN_DIR) and RUN_MODE != "smoke": print("NOTE: run directory exists; a NEW run overwrites it. Use GELV2_RESUME=1 to continue instead.")
    budget["epoch_seconds"] = {}
    m = attach(YOLO(INIT_PATH)); m.train(**KW)
budget["sessions"].append({"mode": RUN_MODE, "resumed": RESUME, "seconds": round(time.time() - t0), "gpu": ENV["gpu"]})
json.dump(budget, open(BUDGET_FILE, "w"), indent=1)
TRAIN_SECONDS = round(sum(budget["epoch_seconds"].values()))
print("training seconds this run so far (sum of epochs):", TRAIN_SECONDS, "| this session:", round(time.time() - t0))
if os.path.exists(SNAP): print("final snapshot check:", verify_snapshot(SNAP))
'''))

cells.append(md("""
## F. Application-relevant checkpoint selection and validation (VALIDATION list only)
Predeclared rule (see `selection_rule.yaml`, frozen before any training): among `best.pt`, `last.pt` and every saved `epochN.pt`, choose the highest
`0.5*F1 + 0.5*exact_count_accuracy(1-6 birds)` on the validation list at the fixed setting conf 0.35 / NMS 0.5 / match IoU 0.5. Ties -> the earlier epoch.
The test lists are never read here.
"""))
cells.append(code('''
import numpy as np
from ultralytics import YOLO
EV = CONFIG["eval_fixed"]
__COUNT_EVAL__
W = os.path.join(RUN_DIR, "weights")
cands = {n: os.path.join(W, n) for n in ("best.pt", "last.pt") if os.path.exists(os.path.join(W, n))}
for ep in sorted(glob.glob(os.path.join(W, "epoch*.pt"))): cands[os.path.basename(ep)] = ep
assert cands, "no checkpoints: training did not produce weights"
cap = 60 if RUN_MODE == "smoke" else None
SEL = {}
for name, path in cands.items():
    m_ = YOLO(path); s = count_eval(m_, SRC, "val_selection.txt", CONFIG["imgsz"], DEVICE, EV["conf"], EV["iou"], EV["match_iou"], cap); s["score"] = 0.5 * s["f1"] + 0.5 * s["exact_count_1to6"]; SEL[name] = s
    print(f"{name:14s} F1 {s['f1']:.3f} P {s['precision']:.3f} R {s['recall']:.3f} exact1-6 {s['exact_count_1to6']:.3f} score {s['score']:.3f}")
def epoch_of(n): return 10 ** 6 if n == "last.pt" else (-1 if n == "best.pt" else int("".join(ch for ch in n if ch.isdigit()) or 0))
CHOSEN = sorted(SEL, key=lambda n: (-round(SEL[n]["score"], 6), epoch_of(n)))[0]
BEST = cands[CHOSEN]; print("selected checkpoint (predeclared rule):", CHOSEN)
best = YOLO(BEST)
def val_on(list_name):
    y = os.path.join(WORKDIR, "val_" + list_name.replace(".txt", ".yaml"))
    open(y, "w").write(f"path: {SRC}\\ntrain: train.txt\\nval: {list_name}\\nnc: 1\\nnames:\\n  0: chicken\\n")
    v = best.val(data=y, imgsz=CONFIG["imgsz"], device=DEVICE, plots=False, conf=0.001, iou=0.6)
    return {"precision": float(v.box.mp), "recall": float(v.box.mr), "mAP50": float(v.box.map50), "mAP50_95": float(v.box.map)}
METRICS = {"val_selection_ultralytics": val_on("val_selection.txt"), "val_selection_counting_fixed_setting": SEL[CHOSEN]}
print(json.dumps(METRICS, indent=2, default=float))
'''))

cells.append(md("""
## F2. Pilot decision aid (pilot mode only)
Prints the pre-registered pilot criteria (`selection_rule.yaml` -> `pilot`) against the validation numbers above. Continue with `full` + `GELV2_RESUME=1` only if they hold.
The criteria were declared from the baseline detectors' DEV numbers before training; the held-out TEST pool is not used.
"""))
cells.append(code('''
import yaml
RULE_PATH = next(iter(glob.glob(os.path.join(SRC, "selection_rule.yaml")) + glob.glob("selection_rule.yaml") + glob.glob("**/selection_rule.yaml", recursive=True)), None)
if RUN_MODE == "pilot":
    if RULE_PATH:
        rule = yaml.safe_load(open(RULE_PATH)); print("rule file:", RULE_PATH, "sha256", hashlib.sha256(open(RULE_PATH, "rb").read()).hexdigest()[:16])
        pc_ = rule["pilot"]; s = SEL[CHOSEN]
        checks = {"val_recall >= %.2f" % pc_["val_recall_min"]: s["recall"] >= pc_["val_recall_min"],
                  "val_precision >= %.2f" % pc_["val_precision_min"]: s["precision"] >= pc_["val_precision_min"],
                  "exact_count_1to6 >= %.2f" % pc_["val_exact_count_1to6_min"]: s["exact_count_1to6"] >= pc_["val_exact_count_1to6_min"]}
        print(json.dumps(checks, indent=2)); print("PILOT", "PASSES the declared floor: continue with full + GELV2_RESUME=1" if all(checks.values()) else "DOES NOT pass: do not spend the remaining budget; review the guide")
    else:
        print("selection_rule.yaml not found next to the notebook/dataset: upload it (training/gel_v2/selection_rule.yaml) to evaluate the pilot criteria.")
else:
    print("not a pilot run")
'''))

cells.append(md("## G. ONNX export, contract check, PyTorch/ONNX quick parity"))
cells.append(code('''
import numpy as np, onnxruntime as ort
ex = CONFIG["export"]
BEST_COPY = os.path.join(WORKDIR, ART_NAME + "_selected.pt"); shutil.copyfile(BEST, BEST_COPY)
onnx_path = YOLO(BEST_COPY).export(format=ex["format"], imgsz=CONFIG["imgsz"], opset=ex["opset"], simplify=ex["simplify"], dynamic=ex["dynamic"], nms=ex["nms"], half=ex["half"],
                                  device="cpu" if DEVICE == "cpu" else DEVICE)
sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
i0, o0 = sess.get_inputs()[0], sess.get_outputs()[0]
CONTRACT = {"input_shape": i0.shape, "input_type": i0.type, "output_shape": o0.shape}
print(json.dumps(CONTRACT))
assert list(i0.shape) == [1, 3, CONFIG["imgsz"], CONFIG["imgsz"]] and list(o0.shape) == [1, 5, 8400], "ONNX contract differs from the production decoder: do not deploy"
vimgs = [os.path.join(SRC, ln.strip()[2:]) for ln in open(os.path.join(SRC, "val_selection.txt")) if ln.strip()][: CONFIG["parity_images"]]
onnx_model = YOLO(onnx_path, task="detect"); PARITY = []
for p in vimgs:
    a = best.predict(p, imgsz=CONFIG["imgsz"], conf=0.25, iou=0.5, device=DEVICE, verbose=False)[0].boxes
    b = onnx_model.predict(p, imgsz=CONFIG["imgsz"], conf=0.25, iou=0.5, device="cpu", verbose=False)[0].boxes
    PARITY.append(int(len(a) == len(b)))
print(f"PyTorch vs ONNX identical counts on {sum(PARITY)}/{len(PARITY)} validation images (the strict check runs on the laptop: scripts/verify_onnx_parity.py)")
'''))

cells.append(md("## H. Training curves, packaging, checksums"))
cells.append(code('''
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    return h.hexdigest()
OUT = os.path.join(WORKDIR, ART_NAME + "_artifacts"); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
files = {ART_NAME + ".pt": BEST_COPY, ART_NAME + ".onnx": onnx_path}
if os.path.exists(os.path.join(W, "last.pt")): files[ART_NAME + "_final.pt"] = os.path.join(W, "last.pt")          # final INFERENCE checkpoint (stripped, not resumable)
if os.path.exists(SNAP): files[os.path.basename(SNAP)] = SNAP                  # genuine RESUMABLE checkpoint (optimizer + epoch)
for ep in sorted(glob.glob(os.path.join(W, "epoch*.pt")))[-3:]: files[ART_NAME + "_" + os.path.basename(ep)] = ep
for dst, src in files.items(): shutil.copyfile(src, os.path.join(OUT, dst))
for extra in ("results.csv", "args.yaml"):
    if os.path.exists(os.path.join(RUN_DIR, extra)): shutil.copyfile(os.path.join(RUN_DIR, extra), os.path.join(OUT, extra))
for extra in ("preparation_report.json", "source_metadata.json", "manifest.csv", "LICENSES.txt"):
    if os.path.exists(os.path.join(SRC, extra)): shutil.copyfile(os.path.join(SRC, extra), os.path.join(OUT, extra))
shutil.copyfile(BUDGET_FILE, os.path.join(OUT, "budget_epoch_seconds.json")) if os.path.exists(BUDGET_FILE) else None
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    rr = [{k.strip(): v.strip() for k, v in r.items()} for r in csv.DictReader(open(os.path.join(RUN_DIR, "results.csv")))]
    col = lambda name: [float(r[name]) for r in rr if r.get(name, "") != ""]          # noqa: E731
    ep = col("epoch")
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for name in [k for k in rr[0] if "loss" in k]: ax[0].plot(ep, col(name), label=name)
    ax[0].set_title("loss"); ax[0].legend(fontsize=6)
    for name in ("metrics/precision(B)", "metrics/recall(B)", "metrics/mAP50(B)", "metrics/mAP50-95(B)"):
        if name in rr[0]: ax[1].plot(ep, col(name), label=name)
    ax[1].set_title("validation metrics (Ultralytics, conf 0.001)"); ax[1].legend(fontsize=6)
    ax[2].plot([int(k) for k in budget["epoch_seconds"]], list(budget["epoch_seconds"].values())); ax[2].set_title("seconds per epoch")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "training_curves.png"), dpi=110)
except Exception as exc: print("curves skipped:", exc)
done_epochs = len(budget["epoch_seconds"])
META = {"name": ART_NAME, "version": "gel-v2-experimental", "run_mode": RUN_MODE, "init": INIT, "init_file": os.path.basename(INIT_PATH) if INIT_PATH else None,
        "init_sha256": sha(INIT_PATH) if INIT_PATH and os.path.exists(INIT_PATH) else None, "selected_checkpoint": CHOSEN, "epochs_completed_in_this_run": done_epochs,
        "status": {"smoke": "SMOKE ONLY - not a candidate", "pilot": "PILOT (run paused, not finished) - not a candidate", "full": "trained, NOT evaluated on held-out data, NOT approved, NOT activated"}[RUN_MODE],
        "seed": SEED, "config": {k: v for k, v in CONFIG.items() if k != "inits"}, "environment": ENV, "training_seconds_sum_of_epochs": TRAIN_SECONDS,
        "budget": {"gpu_hours": BUDGET_HOURS, "epoch_seconds": budget["epoch_seconds"], "sessions": budget["sessions"]},
        "dataset": {"images_by_split_domain": {f"{a}/{b}": n for (a, b), n in sorted(dom.items())}, "train_images": len(tr), "val_images": len(va),
                    "manifest_sha256": sha(os.path.join(SRC, "manifest.csv"))},
        "validation": METRICS, "checkpoint_selection_table": {k: {x: v[x] for x in ("f1", "precision", "recall", "exact_count_1to6", "score")} for k, v in SEL.items()},
        "onnx_contract": CONTRACT, "pytorch_onnx_identical_counts": {"identical": sum(PARITY), "checked": len(PARITY)},
        "resumable_snapshot": verify_snapshot(SNAP)[1] if os.path.exists(SNAP) else None,
        "selection_rule": "training/gel_v2/selection_rule.yaml (frozen before training; sha256 in the repo report)",
        "licence_note": "Ultralytics YOLOv8 is AGPL-3.0; GEL CC BY 4.0 (attribution HAFL); PIO CC BY 4.0. See docs/GEL_V2_TRAINING_GUIDE.md"}
json.dump(META, open(os.path.join(OUT, ART_NAME + "_metadata.json"), "w"), indent=2, default=str)
with open(os.path.join(OUT, "SHA256SUMS.txt"), "w") as fh:
    for n in sorted(os.listdir(OUT)):
        if n != "SHA256SUMS.txt": fh.write(f"{sha(os.path.join(OUT, n))}  {n}\\n")
zip_path = shutil.make_archive(os.path.join(WORKDIR, ART_NAME + "_artifacts"), "zip", OUT)
print("artifacts:", sorted(os.listdir(OUT))); print("download:", zip_path, round(os.path.getsize(zip_path) / 1e6, 1), "MB")
'''))

CE = open(os.path.join(HERE, "count_eval.py"), encoding="utf-8").read().split("import numpy as np", 1)[1]
def fill(text): return text.replace("__CONFIG__", json.dumps(CONFIG, indent=2)).replace("__COUNT_EVAL__", CE)
cells = [dict(cell, source=fill("".join(cell["source"])).splitlines(True)) if cell["cell_type"] == "code" else cell for cell in cells]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
with open(os.path.join(HERE, "train_gel_v2.ipynb"), "w", encoding="utf-8") as fh:
    json.dump(nb, fh, indent=1)

lines = ["# Generated by build_notebook.py. Same values as the Settings cell of train_gel_v2.ipynb.\n"]
for k, v in CONFIG.items():
    if isinstance(v, dict):
        lines.append(f"{k}:\n" + "".join(f"  {a}: {json.dumps(b)}\n" for a, b in v.items()))
    else:
        lines.append(f"{k}: {json.dumps(v)}\n")
open(os.path.join(HERE, "training_config.yaml"), "w", encoding="utf-8").write("".join(lines))
open(os.path.join(HERE, "requirements-training.txt"), "w", encoding="utf-8").write(REQUIREMENTS)
print("wrote notebook, training_config.yaml, requirements-training.txt")
