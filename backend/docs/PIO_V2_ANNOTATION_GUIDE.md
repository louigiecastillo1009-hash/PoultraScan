# Smartphone benchmark: annotation and verification guide

Purpose: build the **independent, human-verified** photograph set on which V2 is judged. It is never trained on. A number computed on unverified or
AI-labelled photographs would measure the model against itself, so the tools **refuse to score anything not signed by a named reviewer**.

Hardware assumed: a Windows 11 laptop, no GPU, no cloud. Nothing here uploads photographs anywhere.

## 1. What to collect (200-300 photographs; recommended minimum 100)

| Bucket (actual chickens) | Recommended verified photos (val + test combined) |
|---|---|
| 0 (negatives: empty pen, feed, people, poster, toy, eggs, reflection) | 40 |
| 1 | 80 |
| 2 | 60 |
| 3 | 60 |
| 4 | 60 |
| 5 | 80 |
| 6 | 80 |
| 7 or more (over-limit) | 60 |

These are *development recommendations*, not statistical guarantees. Per bucket the validation half has half of these; with few photographs per bucket,
confidence intervals are wide and the tools say so (`group_bootstrap_ci`).

Vary on purpose: distance (1-8 m), angle (side, 3/4, front, slight overhead), lighting (daylight, shade, barn light, dusk), background (grass, litter, wire, soil),
breed/colour (white broilers, brown layers, mixed, black), partial occlusion, overlap, edge-cut birds, small/far birds, motion blur, JPEG-compressed phone and WhatsApp-style images.

**Acquisition groups.** Photographs taken in the same visit, of the same flock, or as a burst are *one* group: give them the same `session` value in the metadata file.
The tool also merges near-duplicates automatically (dHash). Splits are made by group, **before labelling**, and then frozen.

**Permission.** Only photographs you own or have consent to use. Metadata must say `authorized_for_research=yes` for each; anything else is skipped and never copied.
Do not upload these photographs to a public site or an external AI service.

## 2. Folder and commands (all local)

```
datasets/smartphone_benchmark/inbox/        <- put photographs here (git-ignored)
datasets/smartphone_benchmark/meta.csv      <- file,authorized_for_research,session,view,distance_m,lighting,environment,breed
```
```powershell
cd backend
venv\Scripts\python.exe scripts\smartphone_benchmark.py init --inbox datasets\smartphone_benchmark\inbox --out datasets\smartphone_benchmark --metadata datasets\smartphone_benchmark\meta.csv
venv\Scripts\python.exe scripts\smartphone_benchmark.py propose --out datasets\smartphone_benchmark --detector legacy   # optional convenience, UNVERIFIED
# ... annotate in CVAT or Label Studio, export YOLO into datasets\smartphone_benchmark\exports\ ...
venv\Scripts\python.exe scripts\smartphone_benchmark.py finalize --out datasets\smartphone_benchmark
venv\Scripts\python.exe scripts\smartphone_benchmark.py audit    --out datasets\smartphone_benchmark
```
`init` freezes the split (`split_freeze.json`). Re-running it is refused (`FROZEN`) so nobody can quietly reshuffle after seeing results.

## 3. Choosing the annotation tool (Windows 11, limited laptop)

Facts below are from the vendors' documentation read this session; I did not install either tool here.

| Tool | Fit | Notes |
|---|---|---|
| **Label Studio** (open source) | Recommended for a weak laptop. `pip install label-studio` in its own venv; runs locally in a browser | Imports model *predictions* as pre-annotations (`proposals/label_studio_tasks_UNVERIFIED.json` + `label_studio_config.xml` are generated). Local files need the local-storage / document-root setting |
| **CVAT** | Good for large batches | Heavier (Docker). Import the generated `cvat_yolo11_proposals_UNVERIFIED.zip` (Ultralytics/CVAT "YOLO 1.1" layout: `obj.data`, `obj.names`, `train.txt`, `obj_train_data/*.txt`) |
| Any other (labelImg, Roboflow desktop) | Allowed | Must export YOLO `.txt` (class 0 = chicken) into `exports/` |

Pre-annotations speed the work but carry **automation bias**: a reviewer who only clicks "accept" ratifies the model's mistakes. To limit this:
* Proposals use a *low* threshold (0.25) so the annotator mainly **deletes** false boxes and **adds** misses.
* `finalize` holds back any image whose exported labels are numerically identical to the proposal unless `review_log.csv` says
  `confirmed_unchanged_from_proposal = yes` for that image. A box-for-box match is legitimate sometimes, but it must be a conscious statement.
* Review **without** proposals for at least 20 % of the images (random, any group) and compare: the disagreement rate is itself a quality number you should report.

## 4. Review log (this is what turns a label into ground truth)

`datasets/smartphone_benchmark/review_log.csv`

```
file,reviewer,reviewed_on,confirmed_unchanged_from_proposal
images/IMG_0412.jpg,R. Example,2026-12-20,
images/IMG_0413.jpg,R. Example,2026-12-20,yes
```
An image enters the benchmark (`verification = human_verified`) only if it has an exported label file **and** a named reviewer. Everything else stays `unlabeled`
and is excluded from every metric.

## 5. Labelling rules (class `chicken`, one box per bird)

| Situation | Rule |
|---|---|
| Whole bird visible | Tight box around the visible body, head to tail, **excluding** a long trailing tail only if it is clearly separate; be consistent |
| Partly occluded (bush, other bird, fence) and **> ~50 % of the body visible** | Box the **visible** part |
| Partly occluded and **< ~30 % visible**, or only a head/leg | Do **not** box. |
| 30-50 % visible | Box if the species is unmistakable; otherwise leave it. *Whatever you choose, apply the same rule to every image* |
| Overlapping birds | One box per bird even if boxes overlap; never merge two birds into one box |
| Cut by the image edge | Box the visible part if > ~50 % is visible |
| Very small/far bird | Box if you can say "chicken" from the pixels alone at normal zoom; otherwise skip |
| Chick / juvenile | Box (class is chicken) |
| Rooster | Box (class is chicken) |
| Reflection (glass, water, shiny metal) | **Do not box** |
| Poster, drawing, toy, statue, screen | **Do not box** |
| Other animals (duck, turkey, pigeon, cat) | **Do not box** |
| Dead / hanging / plucked bird | Do not box (not a live-scan target) |
| Cannot decide | Put the photo aside as `uncertain`; do **not** include it in the benchmark. An ambiguous ground truth is worse than a smaller benchmark |

For crowded photos (7 or more): the count matters for the over-limit decision, but exact counting of 40 overlapping birds is not realistic. For > 12 birds, record
that the image is `>6` and label what is clearly visible; the metrics for the over-limit bucket use only "is it above 6?".

## 6. Quality checks before `finalize`

1. A second person (or the same person a week later) re-labels a random 10 % *blind*; report agreement as counts equal / boxes IoU >= 0.5.
2. No two images from one session end up in different splits (the tool enforces it; `audit` reports `problems: []`).
3. `audit` shows the verified count per bucket, per split and the number of independent groups. Fill gaps by collecting **more groups**, not more photographs of the same flock.
