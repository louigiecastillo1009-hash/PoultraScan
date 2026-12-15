# PoultryScan V2: dataset research

Researched 2026-12-15. **Every fact below was read from the page named, or is marked UNVERIFIED.** Nothing was downloaded. Nothing was fabricated to fill a gap:
where a page did not state a number, the table says "not stated".

## Verdict in one paragraph

No *verified*, *freely downloadable*, **side-view chicken bounding-box** dataset was found. The best verified source for boxes is the Open Images V7 `Chicken` class,
but its per-class counts, camera angles and image licences are not stated on the pages and must be measured before any download. The Roboflow Universe leads could not be read
at all (HTTP 403 to automated fetches) and need a person with a browser. Two datasets I had listed earlier are **not** usable: Chicks4FreeID is top-down and 91.3 GB; the
Zenodo record 14994015 contains no images. Therefore the smartphone domain has to come mainly from **photographs you take and label yourself** (see `PIO_V2_ANNOTATION_GUIDE.md`).

## Verified datasets

| Rank | Dataset (exact name) | Publisher | Images / annotations | Annotation type, format | Viewpoint / device | Licence (as written) | Access / size | Suitable for a box detector? |
|---|---|---|---|---|---|---|---|---|
| 1 | **Open Images V7**, class `Chicken` (`/m/09b5t`) | Google LLC | Global: 1,743,042 train / 41,620 val / 125,436 test images, 600 box classes. **Chicken-specific counts: not stated** (must be counted from the box CSVs) | Boxes (`xclick` manually drawn; `activemil` human-verified to IoU > 0.7); CSV | Web photographs of mixed viewpoints and devices; **angle mix unknown until inspected** | Annotations "CC BY 4.0"; images "listed as having a CC BY 2.0 license" and "you should verify the license for each image yourself" | Free, no login stated. Chicken-only download needs a class-filtered ID list, then `downloader.py` (CVDF) or FiftyOne `classes=["Chicken"]` (the Chicken usage is my inference, only Cat/Dog is shown on the page) | **Yes, after inspection.** Likely mixes chickens with other birds' scenes, roosters, illustrations. Needs per-image licence filtering |
| 2 | **Body weight ... Awka, Nigeria** (Zenodo 14994015) | Isaac U. C. (Nnamdi Azikiwe University) | 200 birds, `.xlsx`, 16.5 kB | Tabular weight + linear measurements | Not a camera dataset | CC BY 4.0 | Open download | **No** (no images). Only relevant to the weight model |
| 3 | **Broiler weights of Cobb Avian** (Mendeley Data `zrs8kk9dvr`, v1) | Abuhussein, Elmessery et al. (Kafrelsheikh Univ.) | "1772 images"; "166 weights"; annotation count not stated | **No annotations stated** | Smartphone ("Redmi 10"); "various views and ages"; chickens-per-image not stated | "CC BY 4.0", but the page footer also states "All rights are reserved, including those for text and data mining, AI training and similar technologies." **The two statements conflict; ask the authors before training** (see `docs/cobb_author_email_draft.md`) | "Download All"; size not stated | **Not as is.** Would need labelling, and the AI-training footer needs clarifying |
| 4 | **Chicks4FreeID** (Hugging Face `dariakern/Chicks4FreeID`) | Daria Kern et al., *Animals* 2025, DOI 10.3390/ani15010001 | 677 images, 1,270 instances; instance masks, semantic masks, identity labels | Masks (boxes derivable); parquet | **"top-down view images"**, Sony RX100 cameras; free-range, 4-27 instances in best-visibility subset | CC-BY-4.0; "Do not use for re-identification of roosters or ducks." | Public; **"Total file size: 91.3 GB"** | **No for this goal**: top-down, not the side view the app uses, and 91.3 GB. Not recommended |

## Not read (UNVERIFIED leads: need a human with a browser)

| Lead | Why it is a lead | Why nothing is claimed |
|---|---|---|
| BClayinghens (PMC11478957), caged laying hens, visible + thermal, reported "63,693 chicken head labels" by a search snippet | Large, annotated | Page returned a reCAPTCHA interstitial; head labels in cages are probably the wrong domain |
| GalliformeSpectra (PMC10792697) | Unknown | Same interstitial; nothing read |
| Roboflow Universe, 10 projects: `chickens/chicken-detection-and-tracking`, `sp-khx3t/chicken_detection-b9lvd`, `innodatatics-cjikw/broiler-chicken-detection`, `opsis-jhhuo/chicken-detection-usb9f`, `annotation-cx7bl/bounding-chickens`, `pjndb/chicken-counting-gr0ix`, `hen-detection-model/henscase2`, `automatedpoultrycounter/hen-5ffgp`, `shanjay/chicken-ui3fl`, `nebras-jay-fkd14/chicken_detection-s7zdb` | Titles suggest box detection / counting of chickens. Search snippets (not page reads) mention CC BY 4.0 for some | All 10 returned **HTTP 403** to automated fetches: name, owner, image count, annotation count, licence, viewpoint and augmentation status are **all unknown** |

### Browser-verification checklist for each Roboflow lead (10 minutes each)
1. Open the project page. Record: image count, box count, classes, task type (detection vs segmentation), **licence text**, last updated, export formats.
2. Look at 20 sample images: side-view / angled / overhead? Real photographs or generated? Single chicken or groups? Smartphone-like?
3. Check **"preprocessing and augmentation"**: many Roboflow versions contain augmented copies. Download only the **un-augmented** version, or you will leak near-duplicates across splits.
4. Reject any project whose licence is missing, non-commercial, or restricts model training.
5. Accept only a dataset that you can export without bypassing a login you do not have. Do not scrape.
Fill the verified facts into `datasets/external/sources_v2.json` (format below) and nothing else.

## Recommended downloads (nothing automatic)

1. **Open Images chicken subset (inspect first, then download only the filtered list).**
   (a) Download only the small box CSVs for validation/test and train (class-filter locally on `LabelName == /m/09b5t`); this gives the real chicken image and box counts without any pictures.
   (b) Keep only images whose per-image licence is CC BY (from the image-information CSV); record author and licence per image (attribution is required by CC BY).
   (c) Download that filtered list only. Open a random 100 and discard cartoons, dead/cooked birds, and overhead/CCTV shots.
   (d) Expect it to be *mixed* quality: the value is *angle and appearance diversity*, not scale of data.
2. **Your own phone photographs of chickens** with consent where people/farms are identifiable; this is the only source that matches the production domain. Target 200-300 verified photographs (benchmark) plus whatever extra you want for training (domain C).
3. **Only if the Roboflow review above finds a clean, licensed, un-augmented side-view set:** add it as domain B.

## Registry format for external sources (`datasets/external/sources_v2.json`, git-ignored)

```json
{"sources": [
  {"name": "openimages_chicken", "domain": "B", "format": "yolo", "root": "datasets/external/openimages_chicken",
   "images_dir": "images", "annotations": "labels", "class_ids": [0], "verification": "source_curated",
   "license": "CC BY 2.0 images (per-image checked) / CC BY 4.0 annotations"},
  {"name": "my_phone_photos", "domain": "C", "format": "yolo", "root": "datasets/smartphone_train_verified",
   "verification": "human_verified", "license": "own photographs"}
]}
```
Supported `format`: `yolo`, `coco` (categories by name, crowd skipped, polygon -> box), `voc`. Registering `verification: unverified_proposal` is **refused** by the tool.
Run `python scripts/prepare_mixed_v2_dataset.py --sources datasets/external/sources_v2.json --benchmark datasets/smartphone_benchmark`.

## What this means for the training mixture

The starting hypothesis (50 % side-view/smartphone, 40 % PIO, 10 % application photographs) **cannot be realised today**: domains B and C are empty. The preparation
script reports this explicitly ("domain B has no training images: its 50 % share cannot be met") and will not pad a domain by duplicating the same photographs more than `--max-repeat` (4) times.
Training only on PIO again would repeat V1, which the specification forbids; V2 pilots must therefore wait for at least some side-view data.
