# V2 final strategy and next dataset (second pass, 2026-12-15)

Supersedes the recommendation section of `V2_SIDE_VIEW_DATASET_RESEARCH.md` and extends `V2_TRAINING_DECISION.md` (Decision C stands). Nothing was trained; no AI API used; no large dataset downloaded (only ~100 MB of Open Images CSV metadata into the session scratchpad).

## 1. Which dataset: evidence

**No public dataset found satisfies the full requirement list** (side/oblique + adult broilers + 1-6 birds + boxes + free + clear licence).

| Dataset | What I verified | Verdict for PoultryScan |
|---|---|---|
| Cobb Avian (inspected 78 photos from 4 of 165 local RAR bundles; `research_local/cobb_detections.csv`, 1,753 photos) | Smartphone oblique shots of **single, mostly young yellow birds** on a kitchen scale, in a bucket, or on litter. Production detector: 1 box in 1,009 photos, 0 in 620 (35 %), 2-3 in 124. No boxes | Single-bird, not groups, not adult. Not a group-detector source. Licence conflict open |
| Open Images V7 `Chicken` (official CSVs, measured) | Val+test: **225 images, 312 boxes**; 79 % have one box, 26 images two, 10 three, 8 four, 3 five, 1 six; **all 225 are CC BY 2.0** (Flickr, per image). 33 thumbnails viewed: backyard hens/roosters, head close-ups, statues, a turkey, a hand-held chick; **1 of 33 shows broilers in a barn**. Train split metadata is 2.26 GB (not downloaded, train chicken count unmeasured) | Real side/oblique photos with boxes and clear per-image licence, but wrong setting (backyard, close-ups). Small side-view prior and hard negatives only |
| ChickenFlow (Guo et al., *Animals* 15(9):1205, South China Agricultural Univ.) | Redmi K30 Pro smartphone video frames (PNG, 1920x1080), floor-system **broilers**, 4,718 images, 90,717 boxes (CVAT), **about 19 birds per image** (derived), 1.2 x 0.5 m corridor at 1 m height. Viewpoint, age, export format, **licence, size: not stated**. Data on a Google Drive link | Closest in setting (smartphone, broilers, farm floor, boxes) but dense and viewpoint unverified. I could not open the Drive folder or see a sample |
| 6,000-image side-view hen dataset (search snippet: CC BY-NC-ND 4.0) | Paper page returned HTTP 403. **Unverified** | NC-ND blocks commercial use and derivatives. Excluded |
| PIO (Zenodo 10.5281/zenodo.16686320) | Re-confirmed: CC BY 4.0, 8.0 GB, YOLO labels; camera and view per subset not stated | Overhead; already used |
| Dense-Chicken | 1-week-old chicks, licence not stated | No |
| Big Broiler | 32.5 GB videos, AGPL-3.0 | No |

## 2. One recommendation

**Next dataset: ChickenFlow, after a 10-minute browser check by you.** I could not inspect it, so I will not tell you to commit disk and time blind.

Official name: ChickenFlow (from "YOLO-SDD: An Effective Single-Class Detection Method for Dense Livestock Production", Animals 2025, 15(9), 1205, https://www.mdpi.com/2076-2615/15/9/1205).
Link (from the paper's Data Availability statement): https://drive.google.com/drive/folders/1Zlwdwq6zLf3U_MOz4jR0BW8PyrUfKuiK
Known: 4,718 images (PNG), 90,717 boxes, CVAT boxes, one class. Unknown: download size, export format, licence, view angle, bird age.

Check in the browser (look at the folder, open about 10 images):
1. Views are oblique or side (not straight down) and birds are not tiny. 2. Format is YOLO txt, or convertible (COCO/VOC/CVAT XML). 3. A licence or permission is stated; if not, email the corresponding author for written permission before training. 4. Size fits your disk.

**Go**: download to `backend/datasets/external/chickenflow/` (git-ignored via `datasets/`), then prepare:
1. Verify and convert labels to YOLO; run the label validator in `scripts/pio_common.py`.
2. Group by source video/session (frames from one video are one acquisition group) and split by group.
3. Make annotation-aware crops that contain 1-6 whole birds (keep crop provenance; chickens under about 15 % visible are not labelled, as in PIO); drop images with more than about 40 birds.
4. Register it in `training/pio_v2/sources_v2.example.json` style registry as domain B with its licence; cap per group.
**No-go** (overhead, tiny birds, or no licence): use Open Images `Chicken` as the fallback. Download only the 225 val+test images from the official `validation-images-with-rotation.csv` / `test-images-with-rotation.csv` URLs, review each (drop statues, turkeys, head close-ups), keep per-image attribution. Expect to keep roughly half.

Either way this does not replace your own photos (section 4).

## 3. Local photographs (authorised, this machine; contact sheets viewed)
| Folder | Files | Reality | Usable as |
|---|---|---|---|
| `static/debug_uploads` | 90 | about 8 stock pictures repeated | 0 |
| `static/uploads/chicken_images` | 363 (308 unique by hash) | tiles/crops of the same stock set and a free-range field | 0 (qualitative only) |
| `static/farm-images` | 7 | illustrations, a stock group photo, an aerial image | 0 |
| `research_local/recognition_eval` | 201 (Wikimedia Commons, licence tracked in manifest.json) | counts labelled by eye; about 91 scenes with no chicken (32 other birds, 20 objects/eggs, 16 other animals, 11 none, 8 people, 5 duck/turkey, per labels.json) | **Hard-negative candidates after a human check** (keep attribution; CC BY-SA terms apply); about 100 chicken photos have counts but **no boxes** |
| Cobb RARs | 1,753 | single young birds | single-bird oblique only, no boxes |
| Previous failed scans | not present as photos locally | none | collect new ones |

Result: **0 verified side-view training images, 0 multi-chicken farm images, about 90 hard-negative candidates (unverified), 0 independent smartphone validation images.** No detector prediction was used as ground truth.

## 4. Annotation workflow and workload (estimates; not measured)
1. Shoot 250-400 smartphone photos over several farm visits: different pens, times, distances (0.5-2 m), side/oblique, 0-8 birds, feeders/buckets/blue containers, some empty pens.
2. `python scripts/smartphone_benchmark.py init ...` groups by session and near-duplicate and freezes the validation/test split before labelling.
3. `propose` writes model-drafted boxes marked UNVERIFIED; correct them in CVAT or Label Studio (correcting is faster than drawing, roughly 20-40 s per image with 1-6 birds).
4. `finalize` accepts only images with a named reviewer. Use `scripts/collect_hard_negatives.py` for empty/equipment photos; an empty YOLO file only for verified zero-chicken images.
Workload: about 300 training + 150 benchmark images = 450 images, roughly 3-5 hours of correction; about 1 hour for about 200 hard-negative reviews; plus the ChickenFlow check and crops.

## 5. Final V2 strategy
| Question | Answer |
|---|---|
| GEL in V2? | Yes, as a capped minority (<= about 10 % of images: sparse/empty pens, small birds), group-split, 3 malformed files dropped, only once target-domain data exists |
| Keep PIO? | Yes, about 10 %: 1-6 bird crops plus a stratified subset of originals; no further PIO needed |
| Best additional dataset | ChickenFlow (after the check); fallback Open Images `Chicken` |
| Mixture | At least 50 % target-domain (own smartphone photos as the largest share, plus public side-view), about 15 % verified hard negatives, about 10 % GEL, about 10 % PIO. Revise to what actually exists |
| Starting checkpoint | **COCO `yolov8n.pt`** (no overhead bias). One comparison arm from `chicken_counter.pt`. Do not start from V1 (overhead-trained) |
| Remaining requirements | gates 3, 4, 6, 7, 8, 10 in `V2_TRAINING_DECISION.md` |
| Conditions before a Kaggle pilot | (a) at least 300 human-verified side-view training images from several sessions/pens; (b) a frozen, human-verified, group-disjoint smartphone benchmark (about 150 images incl. empty and more-than-6 scenes); (c) verified hard negatives; (d) licence recorded for every source and the Ultralytics AGPL route chosen; (e) pilot acceptance criteria signed off |

Unverified in this pass: ChickenFlow images/licence/viewpoint; Open Images train-split counts; the 6,000-image side-view dataset; Roboflow leads (still HTTP 403).
