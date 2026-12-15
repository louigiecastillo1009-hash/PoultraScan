# PoultryScan V2: readiness (2026-12-15)

**Decision: DATASET OR ANNOTATION PREPARATION REQUIRED.**
Tooling, notebook and the frozen selection rule are ready. Training must not start: domains B (side-view) and C (verified app photos) are empty, and no human-verified smartphone benchmark exists.

## Verified locally
- New tests: `test_v2_tools.py` (15), `test_smartphone_benchmark.py` (7), `test_compare_models_v2.py` (14), `test_v2_notebook.py` (7): all passed. **Full backend suite: 1034 passed** after these changes (2 deprecation warnings).
- Domain-A dataset built: 1,041 originals + 591 clean crops in train, 788 groups, 0 groups in two splits, 0 manifest problems.
- Notebook code run as a CPU **smoke** (real V2 data, `chicken_counter.pt` start): data check, checkpoint check, two-stage training, snapshot, ONNX export with contract `(1,3,640,640)->(1,5,8400)` all worked. Its metrics are meaningless (smoke).
- Snapshot design confirmed from real files: Ultralytics' final `last.pt` has `optimizer: None, epoch: -1`; the callback snapshot keeps optimizer, scaler, args, epoch.
- Resume: a CPU run deliberately interrupted after epoch 2 was resumed from the callback snapshot ("Resuming training ... from epoch 3 to 4 total epochs"); `results.csv` then showed epochs 1, 2, 3, 4 with no gap. The final `last.pt` was stripped again (epoch -1, no optimizer), which is why the snapshot copy is required. Tiny run (24 images): proves the mechanism, not model quality.

## Not done
- Hybrid-detector analysis (documented as research only) and augmentation/pilot experiments (need GPU and data). `graphify update .` was run (4540 nodes, 13337 edges).

## Developer steps
1. Collect/verify smartphone photos: `docs/PIO_V2_ANNOTATION_GUIDE.md`.
2. Browser-verify dataset leads and register B/C sources: `docs/PIO_V2_DATASET_RESEARCH.md`.
3. `scripts/prepare_mixed_v2_dataset.py --sources ... --benchmark ...`.
4. Upload privately to Kaggle, import the notebook, run smoke, then pilots (A vs B), then full: `docs/PIO_V2_TRAINING_GUIDE.md`.
5. Compare with `scripts/compare_models_v2.py` on val, then test once. No activation, commit or deploy without explicit authorization.
