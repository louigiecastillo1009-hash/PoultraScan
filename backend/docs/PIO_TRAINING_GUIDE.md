# PIO detector training guide

Status: **the training recipe is ready and its plumbing has been smoke-tested; the full GPU training has NOT been run.**
No trained PIO model exists yet. Every file named below under "Produced by training" appears only after you run the notebook.

## What was prepared (done, reproducible)

| Step | Command (from `backend/`) | Output |
|---|---|---|
| Audit the raw dataset (read-only) | `python scripts/audit_pio_dataset.py` | `docs/pio/pio_dataset_audit.{md,json}` |
| Build the leakage-resistant dataset | `python scripts/prepare_pio_dataset.py` | `datasets/prepared/pio_detection/` |
| Benchmark the existing detector | `python scripts/evaluate_pio_detector.py --split val --label baseline --out docs/pio/eval_baseline_val.json` | JSON report |
| Build the notebook (if you edit its config) | `python training/pio/build_notebook.py` | `training/pio/train_pio_yolo.ipynb`, `training_config.yaml`, `requirements-training.txt` |
| Smoke-test the notebook on a laptop CPU | `python training/pio/run_notebook_locally.py --dataset datasets/prepared/pio_detection --weights models/chicken_counter.pt --workdir <empty dir>` | plumbing check only |

`backend/datasets/` is git-ignored (`/backend/datasets/` in the root `.gitignore`, `datasets/` in `backend/.gitignore`); no dataset file is tracked by Git.

## Run the real training on Kaggle (GPU)

1. **Upload the prepared dataset.** On your laptop zip these from `backend/datasets/prepared/pio_detection/`:
   `images/`, `labels/`, `data.yaml`, `manifest.csv`, `preparation_report.json`.
   Do **not** upload `backend/datasets/PIO/` (raw), `unlabeled_test_2025/`, `.pio_hash_cache.json`, or any `.env` / credential file.
2. Kaggle → *Datasets* → *New dataset* → upload the zip → name `pio-detection-prepared` → **Private**.
3. Kaggle → *Code* → *New notebook* → *File → Import notebook* → `backend/training/pio/train_pio_yolo.ipynb`.
4. Sidebar → *Add input* → your `pio-detection-prepared` dataset.
5. *Session options → Accelerator* → **GPU T4 ×2** (or P100). *Internet → On* (downloads `yolov8n.pt` once; or upload that file as an input and set `BASE_WEIGHTS`).
6. In the Settings cell set `RUN_MODE = "smoke"` and run all. It must finish and pass every assertion (dataset verification, export contract).
7. Change `RUN_MODE = "full"` and run all. A full run refuses to start without a GPU.
8. Download `/kaggle/working/poultryscan_pio_yolo_v1_artifacts.zip` from the notebook's *Output* tab.

No Kaggle API key is used. Nothing in the notebook reads or writes credentials.

### If the session is interrupted
Kaggle sessions end after their time limit or on a disconnect. Re-open the notebook, set `RESUME = True` in the Settings cell and run all: training continues from `runs/poultryscan_pio_yolo_v1/weights/last.pt`. Periodic checkpoints (`epoch*.pt`, every 5 epochs) are also kept in `/kaggle/working/runs/`. To keep them across sessions, *Save Version → Save & Run All (Commit)* stores `/kaggle/working` as notebook output, which can be added as an input to the next session.

### Initial configuration (starting point, not a final setting)
YOLOv8n transfer learning from `yolov8n.pt`, single class, 640 px, 50 epochs, early-stopping patience 15, batch 16, mixed precision on a GPU, seed 0 and deterministic mode, ONNX export at opset 17 with `nms=False` (the same export contract as the production detector). Augmentation is moderate and farmer-camera-like: HSV brightness/saturation, ±5° rotation, 10 % translation, 0.4 scale, horizontal flip, mosaic (switched off for the last 10 epochs). **No** vertical flip, no mixup, no copy-paste. The authoritative values are in `training/pio/training_config.yaml`.

Tune only after the smoke run, and only using the **val** split. Reasons to change something: out-of-memory (lower `batch`), very small objects missed in the val results (raise `imgsz` to 960 or 1280 and re-check CPU latency before accepting it), over-fitting visible in `results.csv` (fewer epochs). More epochs are not automatically better; early stopping decides.

### Produced by training (does not exist until you run it)
`poultryscan_pio_yolo_v1.pt`, `poultryscan_pio_yolo_v1.onnx`, `poultryscan_pio_yolo_v1_last_resumable.pt`, `poultryscan_pio_yolo_v1_metadata.json`, `results.csv`, `args.yaml`, `preparation_report.json`.

## After training (on your laptop)

1. Put the ONNX in `backend/models/candidates/` (never over `models/chicken_counter.onnx`). Keep the metadata JSON next to it.
2. Evaluate on **val** with the existing and the candidate detector and choose thresholds there only:
   ```
   python scripts/evaluate_pio_detector.py --split val --label baseline --out docs/pio/eval_baseline_val.json
   SCAN_DETECTOR_MODEL=models/candidates/poultryscan_pio_yolo_v1.onnx python scripts/evaluate_pio_detector.py --split val --label candidate --out docs/pio/eval_candidate_val.json
   ```
3. Freeze the candidate and thresholds. Run the **test** split once for the final comparison (same two commands with `--split test`).
4. Verify PyTorch/ONNX parity: `python scripts/verify_onnx_parity.py --pt <best.pt> --onnx <candidate.onnx> --images datasets/prepared/pio_detection/images/val --limit 40`.
5. Read the approval rules in `PIO_MODEL_INTEGRATION.md`. A candidate stays experimental until every rule is met; the default server model does not change.


## Outcome of the first full training run and plan for a second phase
The first full run (Kaggle T4, 50 epochs, from COCO `yolov8n.pt`) is downloaded to `models/candidates/` and evaluated in `PIO_MODEL_EVALUATION.md`: large gains on PIO-style imagery, but it lost side-view chickens, so it is **rejected as a replacement**. Do not rerun this notebook unchanged. A second phase should only start after a human-verified side-view / smartphone validation set exists, and should: mix PIO crops with side-view labelled data (or fine-tune from `chicken_counter.pt` with a lower learning rate, frozen backbone and side-view replay), train longer (mAP50-95 was still rising at epoch 50), and treat the side-view check plus the held-out PIO test as release gates. Notes for the notebook: `_last_resumable.pt` is stripped and cannot resume training (save a real `last.pt` if resumability is needed), and the class is named `item` in the checkpoint (set the name to `chicken` in the data file).
