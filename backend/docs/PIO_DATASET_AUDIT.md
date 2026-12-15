# PIO dataset audit and preparation

Everything below was computed from the files in `backend/datasets/PIO/` (read-only) by `scripts/audit_pio_dataset.py` and
`scripts/prepare_pio_dataset.py`. Full tables: `docs/pio/pio_dataset_audit.md` and `.json`; preparation details:
`datasets/prepared/pio_detection/preparation_report.json` (git-ignored, regenerate with the script).

## Source and licence

| Item | Value (verified from the Zenodo record, 2026-12-15) |
|---|---|
| Title | PIO, A Large-Scale Dataset for Broiler Chicken Detection under Real Poultry Farming Conditions, DATASET v.1 |
| Record | https://zenodo.org/records/16686320, DOI 10.5281/zenodo.16686320, version v1, published 2025-08-01 |
| Creators | Keyla Boniche (annotator), Edmanuel Cruz (contact), Universidad Tecnológica de Panamá |
| Paper | Boniche, K., Cruz, E., Rangel, J.C. et al. *Sci Data* (2026), DOI 10.1038/s41597-026-07114-5 (**not read**: the publisher page required a login; no number below is taken from it) |
| Licence | **Creative Commons Attribution 4.0 International (CC BY 4.0)**: use and adaptation allowed with attribution. No other restriction is stated on the record. |
| Attribution to keep | The citation above, in the model card and in any publication using models trained on it. |

## What is actually on disk

```
backend/datasets/PIO/
  Readme.txt, FilePrefixCode.xlsx
  data/images/{train,val}/*.jpg   data/labels/{train,val}/*.txt   data/classes.txt  data/dataset.yaml
  Test 2025/*.jpg                 (73 images, NO label files)
```

| Split | Images | Valid | Label files | Chicken instances | Resolution |
|---|---|---|---|---|---|
| train | 1,035 | 1,035 | 1,035 | 253,426 | 1920×1080 (1,000), 1920×1088 (35) |
| val | 452 | 452 | 452 | 73,857 | 1920×1080 |
| Test 2025 | 73 | 73 | **0** | **no ground truth** | 1920×1080 |
| **Labelled total** | **1,487** | | | **327,283** | |

The Zenodo description states 1,435 images and 327,289 instances; the extracted folders hold 1,487 labelled images and 327,283 valid
instances (plus 5 zero-width rows dropped). The 52-image difference is unexplained by the record; 19 train images carry an
undocumented `K-` prefix. This is reported, not resolved.

## Class mapping (verified, not assumed)
`classes.txt` and `dataset.yaml` define one class, `Pollo` (id 0). Every label row in the labelled splits uses class 0; no other id occurs.
The prepared dataset calls it `chicken`, keeping id 0.

## Integrity
No corrupted images, no images without labels, no labels without images, no empty label files. Problems found: **5 label rows with zero width**
(excluded in preparation, 3 in train and 2 in val); **169 near-identical duplicate boxes** inside single files (119 train, 50 val; kept in the source,
reported); **43 + 24 groups of byte-identical images** (train / val). 32,955 boxes touch an image edge, which shows that partially visible chickens are labelled.

## Chickens per image: the dataset does not match the app's use case

| Chickens per image | Train | Val |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 1 | 0 |
| 2 | 1 | 0 |
| 3 | 0 | 1 |
| 4 | 0 | 1 |
| 5 | 3 | 0 |
| 6 | 0 | 0 |
| 7-10 | 1 | 1 |
| 11-20 | 4 | 1 |
| 21-50 | 110 | 91 |
| >50 | 915 | 357 |

Only **7 of 1,487 images (0.47 %)** naturally contain 1-6 chickens. The median image holds 211 (train) / 115 (val) chickens, the maximum 1,151.
The typical box is small: median long side 54 px (train) on a 1920×1080 frame; 9.6 % of train boxes are under 32 px. The scenes are
broiler-house views, not the close, side-view smartphone photos PoultryScan receives. This is a **domain gap**.

## Leakage in the official split

| Check | Result |
|---|---|
| Near-identical pairs (perceptual-hash distance ≤ 4) **across** official train and val | **2,749** pairs; 291 train and 181 val images affected |
| Near-identical pairs inside train / val / test 2025 | 3,603 / 419 / 9 |
| Neighbouring file numbers that look like neighbouring video frames | about 25 % (train), 22 % (val) |
| Near-duplicate clusters (distance ≤ 6) that mix train and val | 79 of 788 |

`FilePrefixCode.xlsx` documents only environment (Commercial/Prototype) and week (1-6). It does not identify the source video, flock, house or session,
so grouping can only use environment + week plus visual similarity. **Metrics computed on the official val split would be inflated** by frames that
resemble training frames. The 2025 test images come from different houses and dates (D02-D20), but without labels they cannot be scored.

## Preparation method (`scripts/prepare_pio_dataset.py`, seed 42)

1. **Immutable source:** the tool refuses to write inside `datasets/PIO` or into a folder it did not create.
2. **Components:** images are linked when byte-identical or when their perceptual hashes differ by ≤ 6 bits; connected clusters become **components** (788 components; the largest holds 259 images).
3. **Group-aware split:** whole components go to one split (70 / 15 / 15 % of images; the 259-image cluster goes to train). Result: train 1,041, val 223, test 223 original images. The re-check reads the **output** and confirms no component and no source image sits in two splits (`verification.problem_count = 0`).
   The `test` split here is a **leakage-resistant labelled hold-out made from the original train + val images**. The official 2025 test set stays untouched in `unlabeled_test_2025/` (qualitative use only).
4. **Annotation-aware crops for the 1-6 chicken case** (`--crops-per-count 160`): windows of 180-680 px height are anchored on a real chicken; a crop is accepted only when it contains 1-6 chickens ≥ 70 % visible (boxes clipped to the window), and rejected if any chicken is 15-70 % visible (a half-labelled bird). Crops keep native pixels (no resizing), come from the source image's own split, overlap each other by ≤ 0.3 IoU, and at most 2 per image per count. Result: **960 train, 204 val, 204 test crops**, 160 / 34 / 34 per chicken count (1-6), from 502 distinct source photographs.
5. **Original crowded images are kept** in training for robustness (more than 6 chickens must remain detectable).

**Limits of the crops (read before trusting them):** a 1-6 chicken crop is a small window of a crowded broiler house. It gives the model examples of small
groups and clear counts, but the chickens are the same overhead broilers as in the originals, so crops do **not** close the domain gap to smartphone photos.
Counts of crops by chicken number are set by quotas, not by nature, so crop accuracy is not a population estimate. Hundreds of crops from one photograph are
not independent observations (502 source photographs back 1,368 crops).
