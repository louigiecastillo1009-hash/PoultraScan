# Model card: PoultryScan PIO chicken detector (v1)

**Status: trained and evaluated. Decision: REJECTED as a replacement for the existing detector (not activated). Strong on overhead broiler-house imagery (PIO), unsafe on side-view chickens. Evidence: `PIO_MODEL_EVALUATION.md`.**

| Field | Value |
|---|---|
| Name / version | `poultryscan_pio_yolo_v1` (v1), sha256 `69fb8f880b06...` (ONNX) |
| Task | Single-class object detection: `chicken` (class id 0) |
| Architecture | YOLOv8n (Ultralytics), about 3.0 M parameters, input 640×640, output `(1, 5, 8400)` |
| Pretrained checkpoint | `yolov8n.pt` (COCO). The existing production detector was fine-tuned from the same checkpoint. |
| Training data | PIO, prepared by `scripts/prepare_pio_dataset.py`: 1,041 train originals + 960 train crops (1-6 chickens). Selection on val (223 originals + 204 crops). The `test` hold-out (223 + 204) is used only for the final comparison. |
| Training environment | Kaggle GPU via `training/pio/train_pio_yolo.ipynb`; configuration in `training/pio/training_config.yaml` |
| Training result | 50 epochs (no early stop), Tesla T4, 2,476 s. Last epoch on the prepared val split (Ultralytics validator, crops + crowded originals): precision 0.944, recall 0.650, mAP50 0.658, mAP50-95 0.444. Curves: `docs/pio/figures/training_curves.png` |
| Evaluation (held-out test, 1-6 chicken crops, production settings) | precision 0.905, recall 0.826, mAP50 0.869, exact count 57.8 % (existing detector: 0.602, 0.095, 0.145, 4.9 %); "more than 6" detected on 100 % of crowded originals (existing 39 %). Source photographs behind the 204 test crops: 56. **Not smartphone-validated; fails on side-view photographs.** |
| Export | ONNX opset 17, FP32, static shape, no embedded NMS (verified on the real export: input `(1,3,640,640)`, output `(1,5,8400)`; PyTorch/ONNX parity measured) |

## Intended use
Locating and counting chickens in one photograph (1-6 per scan; more must still be detected so the app can ask for a smaller group), feeding the existing per-chicken analysis. It is a **detector only**.

## Not supported / must not be claimed
- It does not measure weight, fat, oil, age or health. PIO has no weight, fat, oil or health labels; none were derived from it.
- It does not measure distance. Camera distances in the app are proposed targets, unvalidated.
- No accuracy claim for smartphone photographs, side or front views, outdoor scenes, other breeds or sizes: **PIO is overhead-style imagery of broilers in two houses in Veraguas, Panama**, and no smartphone validation exists yet.
- No claim of improvement over the existing detector until the held-out and smartphone comparisons are run.

## Known limitations
**Side-view failure:** on 90 side-view photographs without ground truth it found nothing in 26 (existing detector: 5), flagged none as "more than 6" (existing: 15), and on a five-hen photo it found 0 where the existing detector found 5. It was fine-tuned from COCO weights on overhead PIO imagery only. **Undercounts groups of 3-6** about half the time (exact count 41 % at six). Domain gap (above). Very small and densely packed birds (median box 54 px in a 1920×1080 frame). Near-duplicate frames in the official split (handled by re-splitting, but PIO's provenance metadata is only environment + week). Crops are quota-balanced, not natural. The record states 1,435 images; 1,487 labelled images were found on disk (unexplained).

## Licences and attribution
- **Dataset:** PIO, Boniche K., Cruz E., Rangel J.C. et al., Universidad Tecnológica de Panamá. Zenodo 10.5281/zenodo.16686320; paper *Sci Data* (2026), 10.1038/s41597-026-07114-5. **CC BY 4.0**: attribution required; changes (cropping, re-splitting) are indicated in `PIO_DATASET_AUDIT.md`. The paper's own data statement was not readable.
- **Training software and weights:** Ultralytics YOLOv8 code and `yolov8n.pt` are **AGPL-3.0** (the production ONNX metadata already says AGPL-3.0). The ONNX metadata embeds the AGPL-3.0 notice. A derived model carries AGPL obligations for distribution and network use of the covered work. **This has not been legally reviewed**; the project owner must confirm that AGPL-3.0 is acceptable for how PoultryScan is deployed, or obtain an Ultralytics enterprise licence, or use a permissively licensed architecture, before relying on this model beyond research. A public dataset licence does not itself grant rights to the software used to train on it.
- Browser inference (onnxruntime-web, MIT) is unaffected by the above but is a separate component.

## Deployment requirements
Same as the existing detector: ONNX Runtime CPU, 1 thread, 11.67 MB file, about 92 MB peak process memory, about 140 ms per 1-6 chicken image (161 ms on crowded frames) on a local idle CPU (not a Render capacity claim). Activation, validation, fallback and rollback: `PIO_MODEL_INTEGRATION.md`.
