# PoultryScan V2: training guide

**Nothing in this repository starts training, downloads a large dataset, or activates a detector on its own.** Everything below is a recipe you run deliberately.
The production detector `models/chicken_counter.onnx` and the V1 artifacts are untouched.

Files: `training/pio_v2/{build_notebook.py, train_poultryscan_mixed_v2.ipynb, training_config.yaml, requirements-training.txt, selection_rule.yaml}`,
`scripts/{prepare_mixed_v2_dataset.py, smartphone_benchmark.py, compare_models_v2.py, v2_common.py}`.
Regenerate the notebook with `python training/pio_v2/build_notebook.py` (single source of truth; never hand-edit the `.ipynb`).

## 1. Order of work

```
(1) collect + verify smartphone benchmark  ->  (2) register side-view / app sources  ->  (3) prepare mixed dataset  ->  (4) private Kaggle dataset
 -> (5) smoke -> (6) pilots (A vs B [vs C])  -> (7) full run with the chosen start  -> (8) compare on laptop, val, apply the frozen rule -> (9) ONE test evaluation -> (10) decide
```
Skipping (1)-(2) reproduces V1's mistake (PIO only). With no smartphone benchmark the rule's guards are `NOT_EVALUABLE`, and the comparison reports `UNDETERMINED`, never `ELIGIBLE`.

## 2. Starting checkpoints (what each is, what is known)

| Key | File | Facts established here | Risk | Role |
|---|---|---|---|---|
| **A_existing** | `models/chicken_counter.pt` | Loads in Ultralytics 8.4.87; YOLOv8n; 1 class `chicken`; trained with 8.3.85; ~3.0 M params; the production ONNX was exported from it. **Its training data is not documented anywhere in the repo.** | Unknown data; may already contain side-view birds (consistent with the 10-scene check, which is qualitative) | **Primary hypothesis** for V2 start: it already recognises side views |
| **B_pio_v1** | `models/candidates/poultryscan_pio_yolo_v1.pt` | Rejected V1; strong overhead, weak side view | Starting here reproduces V1's bias | Pilot comparison arm |
| **C_coco** | `yolov8n.pt` (Ultralytics download) | COCO-pretrained generic detector; 80 classes -> reset to 1 | Generic; V1 started here and failed | Reference only, not recommended as the main start |

Decision rule: run the **same short pilot** (same data, seed, schedule) from A and from B (and C if budget allows) and compare on the **validation** lists with `compare_models_v2.py`. Do not choose by training loss.
A **hybrid** (existing detector as primary, V1 as conditional secondary for overhead scenes) is *not* implemented: it is a research alternative. Its only evidence so far is the existing V1/existing prediction dumps (complementary by *domain*, not by scene), and it would double inference cost on a ~512 MB server.

## 3. Dataset preparation (laptop, no GPU)

```powershell
cd backend
venv\Scripts\python.exe scripts\prepare_mixed_v2_dataset.py --sources datasets\external\sources_v2.json --benchmark datasets\smartphone_benchmark
```
Output: `datasets/prepared/poultryscan_mixed_v2/` (git-ignored; V1's `pio_detection/` is never written to; the tool refuses to write inside it).

| Item | What it is |
|---|---|
| `images/`, `labels/` per split | PIO originals (long side <= 1280, recorded in `transform`), **strict clean crops**, side-view / app photographs, V1 val/test crops (`crop_v1`, never trained on) |
| `manifest.csv` | 15 columns per image: `file, split, domain, kind, source_dataset, source_id, annotation_id, group, boxes, verification, transform, sha256, license, width, height` |
| `train.txt` | train list with within-train repeats (the mixture). The notebook reads this; unique count is reported separately |
| `val_selection.txt`, `val_domain_{A,B,C}.txt`, `test_domain_*.txt` | domain-aware validation lists (selection = all B/C val + a matched share of A) |
| `preparation_report.json` | counts per split/domain/kind, mixture plan with notes, excluded benchmark near-duplicates, verification result |

Guards: split by near-duplicate **component** (PIO keeps V1's split of every source photograph); `unverified_proposal` sources are refused; benchmark near-duplicates are excluded (dHash <= 6); the tool exits non-zero if any manifest count disagrees with its label file.

**Current state (this machine):** only domain A exists: 1,041 + 591 train images (1,632 unique, no repeats), 788 groups, 0 groups in two splits. B and C are empty, so the target mixture 50/40/10 is **not realised** (the report says so).

### Crop-edge policy (the V1 inconsistency)
V1 kept boxes >= 70 % visible, ignored < 15 %, rejected between. That leaves half-labelled slivers. V2 uses `strict_crop_plan`: every box is >= 95 % inside the window or <= 2 % inside, otherwise the **window is rejected**. Evaluation is not weakened: V1's val/test crops are still reported (`crop_v1`) and are never trained on.

## 4. Kaggle set-up (private, one time)

1. Zip from `datasets/prepared/poultryscan_mixed_v2/`: `images/`, `labels/`, `train.txt`, `val_selection.txt`, `val_domain_*.txt`, `data.yaml`, `manifest.csv`, `preparation_report.json`. **Do not** include `test_domain_*.txt`/`images/test` if you want to be strict (the notebook never reads them); **do not** include the raw PIO folder, the benchmark, credentials, or photographs you may not share.
2. Kaggle -> Datasets -> New dataset -> upload -> **Private**. Repeat for the checkpoints (`chicken_counter.pt`, `poultryscan_pio_yolo_v1.pt`) as a second private dataset.
3. New notebook -> File -> Import -> `train_poultryscan_mixed_v2.ipynb`. Add both datasets as inputs. Accelerator: **GPU (T4 / P100)**. Internet: on only if you use `C_coco`.
4. No Kaggle API key or secret is used anywhere.
Free Kaggle GPU quota is limited and sessions end after hours; this is why the run is staged and resumable.

## 5. Modes (`PIO_RUN_MODE`, environment variable or edit the Settings cell)

| Mode | Purpose | Typical cost | Notes |
|---|---|---|---|
| `smoke` (default) | Prove plumbing: data check, checkpoint check, 2 epochs on 2 % of the data, callback, resume snapshot, val lists, ONNX export + contract | minutes (CPU ok with `PIO_ALLOW_CPU=1`) | Output is **not a model** |
| `pilot` | 15 epochs, equal settings, to compare starts (`PIO_INIT=A_existing` / `B_pio_v1` / `C_coco`) and seeds (`PIO_SEED`) | tens of GPU minutes each | Never a candidate; use it only to choose |
| `full` | `epochs` from the config (60, patience 20) | a few GPU hours | Needs a GPU; refuses CPU |

## 6. Forgetting controls and schedule
* Mixed-domain data every epoch (the main control).
* Conservative AdamW `lr0 = 0.0005`, cosine decay to `lrf = 0.1`, 2 warm-up epochs.
* **Two stages:** stage 1 freezes the first 10 layers for `freeze_epochs` (10; 3 in pilot) so the head adapts first; stage 2 trains everything from stage 1's weights.
* Domain-aware early stopping: Ultralytics early-stops on the `val_selection.txt` list, which is deliberately B/C-heavy and contains a matched share of A. It is a proxy; the real selection uses the frozen rule on the laptop.
* Seeds are fixed (`seed`, `deterministic`); run >= 2 seeds in the pilot before believing a difference smaller than the seed-to-seed spread.

## 7. Augmentation study plan (not yet run)
Defaults chosen for side-view phone photographs: HSV (h .015 s .5 v .35), `degrees` 3, translate .1, scale .5, perspective .0005, `fliplr` .5, `flipud` 0, `mosaic` .7 (closed for the last 10 epochs), `erasing` .2, no mixup/copy-paste.
Rationale: **horizontal flip is valid** for side views; **vertical flip and large rotations are not** (an overhead image can be rotated freely, a side view cannot). Mosaic is reduced because it creates unrealistic compositions with many small chickens and half-cut birds, which pushes the model toward the PIO look.
Run one-factor ablations in `pilot` mode on A_existing: (a) mosaic 0.3 vs 0.7 vs 1.0, (b) scale 0.3 vs 0.5 vs 0.7, (c) erasing 0 vs 0.2, (d) hsv_v 0.2 vs 0.35. Compare **smartphone val exact count** with seed spread. Blur / JPEG compression augmentations are not available as Ultralytics arguments without custom Albumentations; add them only if the pilot shows a robustness gap on compressed photographs.

## 8. Resolution and small objects
* 640 is the reference and the ONNX contract `(1,3,640,640) -> (1,5,8400)`. **Measured on V1 (validation crops): 800 and 960 gave no gain** (exact 60.8 % / 52.9 % vs 60.3 %) and cost 1.6x / 2.3x time. 768/960 should only be reconsidered with *smartphone* evidence, and would change the ONNX shape and the server decoder.
* **Tiled inference** is a conditional recovery for far/small birds, not part of V2 training; evaluate it later on the verified smartphone `small` subset only.

## 9. The resumable checkpoint (important, verified)
Ultralytics **strips the optimizer** from `last.pt` at the end of training (`strip_optimizer`), so a *finished* `last.pt` cannot be resumed; the old V1 notebook's `last.pt` "resume" would only work for an interrupted run, and its packaged copy would not resume at all.
V2 copies the in-training checkpoint through the `on_model_save` callback to `<run>_resume_snapshot.pt` every epoch (atomic `os.replace`), and `verify_snapshot` asserts it contains `optimizer`, `train_args` and `epoch` before accepting it. The snapshot is packaged with the artifacts.
To resume after a Kaggle timeout: download `*_resume_snapshot.pt` from `/kaggle/working`, upload it as a dataset (or keep it in the session), put it at `WORKDIR/<RUN_TAG>_resume_snapshot.pt`, and run with `PIO_RESUME=1` and the same `PIO_INIT`/`PIO_SEED`/`PIO_RUN_MODE`.
**Smoke-verified on this machine, see section 12.**

## 10. After training (laptop)
```powershell
# 1. copy the downloaded .onnx to models\candidates\ (git-ignored). Never overwrite models\chicken_counter.onnx.
venv\Scripts\python.exe scripts\verify_onnx_parity.py --candidate ... --out docs\pio_v2\parity_<tag>.json
venv\Scripts\python.exe scripts\compare_models_v2.py --split val `
    --model existing=legacy --model v1=candidate:models\candidates\poultryscan_pio_yolo_v1.onnx:0.25 --model v2=candidate:models\candidates\<tag>.onnx:0.25 `
    --parity-report docs\pio_v2\parity_<tag>.json --out docs\pio_v2\compare_val.json
```
Tune the operating confidence **on validation only** (`scripts/tune_pio_thresholds.py`), freeze it, then run the test split exactly once:
`compare_models_v2.py --split test --i-accept-final-test --expected-rule-sha256 <hash recorded in selection_rule.yaml's report>`. The tool refuses otherwise.
Activation of a detector remains a separate, explicit, authorised step (`CHICKEN_DETECTOR_MODEL=candidate`); nothing here changes the default.

## 11. Pre-registered selection rule (`training/pio_v2/selection_rule.yaml`)
Written before any V2 training. Guards (all compared with the existing detector on identical images): smartphone val 5-6 and 1-chicken exact count not worse; zero-detection rate not worse by > 2 points; PIO over-limit detection >= 95 %; smartphone over-limit not worse; negative false-positive rate <= existing + 2 points; median latency <= 1.25x; ONNX <= 20 MB; PyTorch/ONNX parity >= 95 %. Ranking among eligible: smartphone exact count 1-6, then 5-6, then MAE, then PIO crops exact count.
Final approval additionally needs **>= 100 verified smartphone test images from >= 20 independent acquisition groups**, a group-bootstrap lower bound above the existing detector's estimate, and the project owner's AGPL-3.0 review. The 95 % precision/recall/exact-count figures are **development targets, not guaranteed outcomes**.

## 12. Verification performed on this machine
See `docs/PIO_V2_READINESS.md` (smoke run with the real V2 data on CPU, snapshot content, a real 1-epoch resume, ONNX contract).

## 13. Licence and legal notes
Ultralytics code and weights are **AGPL-3.0**; whether that is acceptable for the hosted product is an unresolved legal question for the project owner (not decided here). PIO is CC BY 4.0 (attribution kept in `manifest.csv` `license`). Open Images images are CC BY 2.0 per-image with no warranty: verify each image and keep attribution. The Cobb/Mendeley images carry a conflicting "AI training" reservation: do not use them without written clarification.
