# Smartphone validation protocol (detection recovery and counting)

Purpose: produce the target-domain evidence that every detector study so far lacks (no labelled smartphone, side-view or equipment-scene data exists). It uses the existing tools and the frozen criteria in `docs/recovery/acceptance_criteria.yaml`; nothing here trains a model or calls an AI provider.

A small set can show a *failure*; it cannot prove 95% accuracy. Report counts with confidence intervals and never state a percentage target as met from a few dozen photos.

## 1. Capture

- Phones: at least two different models, default camera app, no digital zoom, flash off, normal farm lighting; include one hard condition (low light or backlight).
- Scenes: chickens in the real pens/yards where the scanner will be used. 1, 2, 3, 4, 5 and 6 chickens; walking, standing, sitting; some partly hidden by others or by fencing.
- Angles: eye-level side, oblique downward (about 45 degrees), and overhead where practical. Distances about 0.75, 1, 1.5 and 2 m (experimental distances, not operating limits).
- **Include equipment and empty scenes:** feeders, drinkers, buckets, blue containers, stands, shoes, bags, empty pen. At least one third of the photos should contain no chicken or only non-chicken objects.
- **Hold-out discipline:** photograph each pen/day/session as one *acquisition group*. Whole groups go to dev or to acceptance; a group is never split. Acceptance photos are not looked at while tuning.
- Keep the original files untouched. Overlays, crops and annotation exports are written elsewhere.

## 2. Preparation (existing tools)

```
python scripts/smartphone_benchmark.py init --inbox datasets/smartphone_benchmark/inbox --out datasets/smartphone_benchmark --metadata meta.csv
python scripts/smartphone_benchmark.py propose ...        # optional: model boxes for the annotator, marked UNVERIFIED, never a label
```
`init` drops near-duplicates into groups and freezes the dev/test split by group before any labelling. `meta.csv` records phone, angle, distance, lighting, group size and pen. Annotate in CVAT or Label Studio following `docs/PIO_V2_ANNOTATION_GUIDE.md`: every real chicken boxed, partly hidden birds boxed when more than half is visible, nothing else boxed.

```
python scripts/smartphone_benchmark.py finalize ...       # only images whose review_log names a reviewer become human_verified
python scripts/smartphone_benchmark.py audit ...          # counts per group size/split/group, leakage check; evaluators refuse unverified images
python scripts/collect_hard_negatives.py collect --images DIR --out research_local/hard_negatives
python scripts/collect_hard_negatives.py finalize --out research_local/hard_negatives
```
A person labels each collected crop `chicken`, `not_chicken` or `unsure` plus a category. A suggestion from the object validator is never a label. When a photo has both chickens and objects, every real chicken is labelled `chicken`. The hard-negative split is a function of the photo hash, so crops of one photo cannot straddle dev and test.

## 3. Evaluation

1. Add the verified smartphone images as a new pool in `scripts/evaluate_recovery.py` (`pools()`), run `infer` for `original`, `pio_v1` and `gel_v2`, then `scripts/analyze_recovery.py` with the criteria file **unchanged**.
2. Select triggers and thresholds on dev groups only; score acceptance groups once.
3. Required reporting: exact count 0 / 1-6 / over six per group size and per phone; missed and extra birds; duplicates; false positives on every equipment category; empty-scene detections; recovery invocation rate; added latency and whole-process memory on the target server.
4. Smartphone guard: equipment or empty images with a new detection must not increase against the original detector.

## 4. Decision and acceptance

Use the frozen decision mapping. A candidate is only considered further when it satisfies the criteria on *smartphone* acceptance groups, and the GEL V2 rejection is changed only by a new documented review, never by a recovery result alone. Any activation stays behind an explicit, default-off flag with a rollback instruction.

## 5. Record keeping

Store: phone model, OS camera version, app build, detector model sha256, criteria sha256, reviewer names, date. Do not store farmer personal data or identifiable people in photos; blur faces before sharing.
