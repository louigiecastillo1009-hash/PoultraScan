# GEL Broiler Chicken dataset audit

Reproduce: `python scripts/audit_gel_dataset.py` (read-only; writes `docs/gel/gel_audit.json` and three contact sheets).
Source: Roboflow `gel/broiler-chicken-hh3fw` **v8**, exported 2024-11-01, as found in `datasets/GEL/` (not re-downloaded; the folder is git-ignored).

## Facts measured
| Item | Value |
|---|---|
| Images / splits | 2598 total: train 1819, valid 520, test 259 (every image has a label file) |
| Classes | 1 (`chicken`) |
| Boxes | 87,570; 131 images with an empty label file |
| Image size | all 1280x1280 (square, resized by the export) |
| Chickens per image | median 17-21, mean ~34, max 322; only 20-23% of images have 1-6 chickens, 72-76% have more than six |
| Box size | median 0.4% of the frame (5th-95th pct 0.19%-0.62%): small birds |
| Invalid label rows | 3 train files with one malformed row each (listed in `gel_audit.json`) |
| Exact duplicates | 1 group |
| Near duplicates (dHash, lower bound) | 325 pairs, **148 across splits** |
| Acquisition groups (file names `rpi_<date>_<time>_cam_<n>`) | 398 camera-day groups, 18 cameras, 28 days; **267 groups appear in more than one split** |

## Camera domain (judged by eye on contact sheets, seeded sample of 36)
Every sampled image is a fixed, high, **overhead/oblique** view of white broilers on litter inside a commercial house (Raspberry Pi cameras). No smartphone photos, no side views, no single-bird close-ups, no hands, cages, or outdoor/free-range birds. Boxes are generally tight and consistent on isolated birds; in dense clusters (100+) boxes overlap heavily and some birds are likely missed.

## Verdict
* **Useful for**: teaching the detector many small, white, overhead broilers, and for count recall in crowded flocks.
* **Not representative of PoultryScan's use** (smartphone, side/angled, 1-6 birds, mixed breeds and colours). Like PIO, it risks the failure seen with the PIO V1 candidate on side views. It must be a **minority, capped** part of a mixed training set and can never stand in for a smartphone benchmark.
* **Leakage**: the supplied split is **by image, not by camera/day**. 267 of 398 camera-days span splits and 148 near-duplicate pairs cross them. Reported GEL validation/test scores are therefore optimistic. The V2 preparation must re-split by camera-day group (and by near-duplicate component).
* **Ground truth is box-only.** No weights, fat, or oil: GEL cannot be used to calibrate or retrain any weight, fat, or oil regression.
* **Licence**: README states CC BY 4.0 (attribution required: University of Agricultural, Forest and Food Sciences HAFL, Switzerland, via Roboflow Universe). Keep the attribution in any model card. This is the dataset's self-declared licence; I could not verify it independently. Models trained with Ultralytics are AGPL-3.0 (or need an Ultralytics enterprise licence): decide before distributing weights.
* Three malformed label rows should be dropped, not repaired.
