# V2 side-view / smartphone dataset research (2026-12-15)

Builds on `PIO_V2_DATASET_RESEARCH.md` (not repeated). Re-read this session: the three datasets named in the brief. Nothing was downloaded. "Not stated" means the page I read did not say; it does not mean "no".

## Verified this session (pages read 2026-12-15)
| | Broiler weights of Cobb Avian | Dense-Chicken (Lv et al., 2023) | Big Broiler Dataset |
|---|---|---|---|
| Source | Mendeley Data `zrs8kk9dvr` v1, DOI 10.17632/zrs8kk9dvr.1 | Listed in Li (2025) survey, *Poultry Sci.* 104(2):104784 (PMC11762189); data on a OneDrive link in the survey's Table 1 | github.com/decide-ugent/big-broiler-dataset; data at datasets.ilabt.imec.be |
| Publisher | Kafrelsheikh Univ. / Al-Azhar Univ. (Abuhussein, Elmessery et al.), 25 Mar 2024 | South China Agricultural Univ. (inferred from the share domain; not stated in the survey) | decide-ugent (UGent; the README does not name the university); CV4Animals 2025 workshop paper |
| Size | not stated | not stated | ~32.5 GB labelled (102 videos); ~80 GB unlabelled |
| Content | "1772 images", "166 weights", 600 birds | 600 images from 20 videos, 1280x720, bounding boxes + key points | 102 labelled videos, 898,607 frames, 3,560 tracks, per-track boxes + 23 behaviours |
| Camera / view | Redmi 10 smartphone; "various views and ages"; top/side not stated | Smartphone on a 50-100 cm bracket; angle not stated | Setup 1 medium pen, setup 2 "angled view", setup 3 "overhead"; device not stated |
| Birds | Cobb broilers, daily for 45 days | **one-week-old chicks**, dense | broilers 10-40 days |
| Birds per image | not stated | dense scenes (not 1-6) | ~35 tracks per clip on average (derived) |
| Boxes | not stated (earlier research: none) | yes (format not stated) | yes, tracked; masks not stated |
| Weight GT | 166 scale weights (pairing to images unclear; see `cobb_author_email_draft.md`) | no | not stated |
| Licence | CC BY 4.0 on the page; earlier research found a footer reserving AI-training rights: **conflict unresolved** | **not stated** | **AGPL-3.0** (code and data) |
| Free download | "Download All" shown; login not confirmed | OneDrive link; free-ness not stated | direct HTTP zip, no payment stated |

## Local, authorised photographs (Phase D)
* `static/debug_uploads/`: 90 files; viewed as a contact sheet. They are **stock/web pictures** (isolated single hens on white, a free-range field, a farm aerial, stretched/artefacted 4000x4000 copies), roughly 8 distinct pictures repeated. Not smartphone farm scans, licence unknown, many duplicates. **Usable for training/benchmark: 0.** They can serve as qualitative smoke checks only.
* `datasets/chicken_weight/`: 385 images (Cobb-derived weight work). Not inspected for boxes this session; none are verified detection ground truth.
* `datasets/prepared/visual_comparison`, `unlabelled_disagreement`: model-output review sets. Model predictions are **not** ground truth.
* No human-verified side-view box set exists locally. The V2 gate (>= 300 side-view training images, verified smartphone benchmark) is **unmet**; 300 is a minimum floor in `PIO_V2_READINESS.md`, not evidence of sufficiency: also check diversity (farms, sessions, distances, lighting), annotation review and group independence.

## Ranking (PoultryScan relevance, not size)
Criteria in the brief's order: smartphone side view, adult broilers, 1-6 birds, accurate boxes, diversity, hard negatives, licence, effort, YOLO fit.
| Rank | Source | Why | Blocker |
|---|---|---|---|
| 1 | **Your own smartphone photos** (new collection, protocol in `PIO_V2_ANNOTATION_GUIDE.md`, tool `scripts/smartphone_benchmark.py`) | Only source in the true target domain; includes hard negatives | Collection + human annotation time |
| 2 | **Open Images V7 `Chicken`** (free; boxes, CC BY 4.0 annotations; images CC BY 2.0, verify each) | Real photos with varied angles; many close, 1-6 bird scenes plausible | Chicken counts, angles, breed/roosters/illustrations all **unmeasured**; per-image licence filter |
| 3 | **Cobb Avian (Mendeley)**, already partly local | Smartphone, adult-range broilers, multiple views | No boxes (must annotate), unclear view mix, **licence/AI-training conflict**, authors not yet asked |
| 4 | Big Broiler (angled setup 2 only) | Real broilers, tracked boxes, angled view | 32.5 GB all-or-nothing, AGPL-3.0 data (copyleft concern), video frames strongly correlated, unknown camera |
| 5 | Dense-Chicken | Smartphone, boxes | One-week-old chicks, dense, licence unstated, OneDrive link |
| - | GEL / PIO | Overhead only | Not side view (see `gel/model_comparison/`) |

## Recommendation
**Next dataset to acquire: Open Images V7, class `Chicken`, filtered download** (official: storage.googleapis.com/openimages / CVDF downloader or FiftyOne `classes=["Chicken"]`; free; size small if class-filtered, not measured). First step is a *count-only* pass over the box CSVs and a 100-image manual look to measure side/oblique share, group sizes, and licence per image; then annotate gaps. Do this in parallel with the highest-priority action: **collect and label your own smartphone photos**, because no public set is verified to replace them. Ask the Cobb authors about AI-training use (draft exists, unsent) before any Cobb detection labelling. Remaining blockers: licence clarity (Cobb, Dense-Chicken), annotation labour, Roboflow leads still unverified (HTTP 403 to automated reads).
