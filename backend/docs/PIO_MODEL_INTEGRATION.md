# Integrating a PIO-trained detector (safe, switchable, reversible)

**Status: the switching mechanism is implemented and tested. A trained candidate (`poultryscan_pio_yolo_v1`) now exists and was evaluated, but it is REJECTED as a replacement (see `PIO_MODEL_EVALUATION.md`): it fails on side-view chickens. Nothing was activated; the existing detector is the only one used. Do NOT set `CHICKEN_DETECTOR_MODEL=candidate` on a deployment for this file.**

## What changed in the application
| File | Change |
|---|---|
| `scan_cv/output_adapter.py` (new) | Identifies the ONNX output layout from its shape (`channels_first (1,4+C,N)`, `channels_last`, `end_to_end (1,K,6)`) and decodes to one canonical form. Unknown layouts are **refused**, never guessed. |
| `scan_cv/detector.py` | `CHICKEN_DETECTOR_MODEL=legacy` (default) or `candidate`, plus `CHICKEN_DETECTOR_CANDIDATE_PATH`. On load a candidate is validated (3-channel square static input, recognised output layout). If the switch is off, the path is missing or unset, or validation fails, the **legacy detector is used** and the reason is recorded. `SCAN_DETECTOR_MODEL` (explicit file path) behaves exactly as before. `model_info()` reports mode, version, file, size and sha256. |
| `scan_cv/pipeline.py` | `count_audit.detector` records `{mode, version, file}` for each scan. |
| `services/measurement_status.py` | Server diagnostics include the active detector. |
| Preprocessing, NMS, coordinate mapping, group limit (6, applied after detection), recovery, weight / fat / oil / health / saving | **Unchanged.** The detector still returns every box; nothing truncates to six. |

Existing detector tests (`test_onnx_detector`, `test_enhanced_detection`) pass unchanged. New tests: `tests/test_output_adapter.py` (11) and `tests/test_detector_selection.py` (13: default, missing path, missing file, valid candidate, three kinds of incompatible export, corrupt file, rollback, unknown value, explicit override, end-to-end export decoded through the real `detect()` including letterbox padding).

## Why the first target is YOLOv8n
The production model is YOLOv8n with output `(1, 5, 8400)`. A YOLOv8n fine-tune exports the **same contract**, so no decoding change is needed. YOLOv10 (used in the PIO paper) exports an end-to-end `(1, 300, 6)` tensor; the adapter can decode it, but there is no evidence it would be more accurate or lighter here, so it was not chosen. Choose YOLO11n / YOLOv8s etc. only if benchmarks on **smartphone-domain** photos justify it.

## Browser (live camera) detector
The live camera runs the legacy ONNX copy (`frontend/public/models/chicken_counter.onnx`, copied by `frontend/scripts/prepare-live-assets.mjs`; the URL is `VITE_LIVE_MODEL_URL`). It is the same 640 px, `(1,5,8400)` format. A candidate that passes approval can be tested live by pointing `VITE_LIVE_MODEL_URL` at its copy; a different output layout would need the adapter ported to `live/yolo.js` first. The backend scan remains authoritative; if frontend and backend use different detectors, compare their counts before shipping (the file `live/yolo.js` currently only decodes the legacy layout).

## Enabling a candidate on a server (only after approval)
1. Copy the approved `poultryscan_pio_yolo_v1.onnx` and its `_metadata.json` into `backend/models/candidates/`.
2. Set `CHICKEN_DETECTOR_MODEL=candidate` and `CHICKEN_DETECTOR_CANDIDATE_PATH=models/candidates/poultryscan_pio_yolo_v1.onnx`, restart.
3. Check `GET` the diagnostics (or `count_audit.detector` of a scan): `mode` must be `candidate`. If it says `legacy` with a `fallback_reason`, the candidate was rejected and nothing is at risk.

## Rollback
Unset `CHICKEN_DETECTOR_MODEL` (or set it to `legacy`) and restart. The legacy file `models/chicken_counter.onnx` and `chicken_counter.pt` are never modified or replaced.

## Verified with the real candidate
`tests/test_candidate_artifacts.py`: the ONNX hash equals the training metadata; contract `(1,3,640,640)` -> `(1,5,8400)` is accepted; it loads through `CHICKEN_DETECTOR_MODEL=candidate`, reports `version v1` and its sha256; unsetting the switch returns to the existing detector (sha256 `907f7cf0...`). `scripts/evaluate_pio_detector.py --detector candidate` exits with code 3 if the candidate would fall back, so a fallback can never be reported as a candidate result. The browser decoder gave the same counts as the Python path on 20 of 20 candidate outputs (decoder check, not a browser run); the browser still uses only the existing model.

Threshold choice: the production defaults (confidence 0.5, NMS IoU 0.5, min box 3 %) stay. The validation-selected setting (0.55 / 0.5 / 1.5 %) was not significantly better on the test split, so no per-model configuration was added.

## Approval rules (all must hold before the default changes)
- Held-out detection and counting results (`evaluate_pio_detector.py --split test`, thresholds frozen on `val`) are better than the existing detector, with counting measured separately from mAP.
- **Smartphone-domain validation exists** (independent counts, 1-6 chickens, several distances). Without it the candidate stays *experimental*.
- No regression on single-chicken photos; over-limit scenes (7+) are still detected; no truncation to 6.
- ONNX contract verified; PyTorch-ONNX parity reported (`verify_onnx_parity.py`; compare with the legacy reference in `PIO_MODEL_EVALUATION.md`).
- CPU latency and RSS acceptable on the deployment size (legacy reference: 141 ms median, 86 MB RSS, 1 thread). Do not load two detectors at once.
- Downstream checks pass: individual chicken association, weight, fat/oil, health, automatic saving. Weight / fat / oil formulas, the one-decimal truncation, oil density 0.91 g/mL and Research Details are untouched; only the box that feeds them could change, and a changed box must be re-evaluated, not assumed better.
- Licences recorded (`PIO_MODEL_CARD.md`).

## Resource and deployment hygiene
Training dependencies are separate (`training/pio/requirements-training.txt`) and never added to `requirements.txt`. `datasets/`, `training/**/runs`, checkpoints and unapproved candidate `.onnx/.pt` files are git-ignored, so they cannot reach GitHub or the deployment image.
