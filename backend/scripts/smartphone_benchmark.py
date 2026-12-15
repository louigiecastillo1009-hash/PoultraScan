"""Independent smartphone benchmark: inventory, frozen group splits, annotation proposals, human-verification gate, audit.

Nothing in the benchmark is ever trained on. Ground truth exists only for images a named person verified. Model proposals are
convenience for the annotator and are written to proposals/ only, never to labels/.

Workflow (details: docs/PIO_V2_ANNOTATION_GUIDE.md)
  1. init      inventory the photographs in --inbox, drop near-duplicates into acquisition GROUPS, freeze val/test split BY GROUP before labelling
  2. propose   (optional) model-proposed boxes for the annotator: CVAT YOLO 1.1 zip and/or Label Studio tasks JSON. Marked UNVERIFIED.
  3. (human)   annotate / correct every image in CVAT or Label Studio, export YOLO into exports/
  4. finalize  copy exported labels into labels/ and mark images human_verified ONLY if review_log.csv names a reviewer for them
  5. audit     counts per group size, per split, per acquisition group, leakage; the evaluator refuses unverified images

  python scripts/smartphone_benchmark.py init --inbox datasets/smartphone_benchmark/inbox --out datasets/smartphone_benchmark --metadata meta.csv
"""
import argparse
import collections
import csv
import json
import os
import shutil
import sys
import zipfile
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2  # noqa: E402

import pio_common as pc  # noqa: E402
import v2_common as v2  # noqa: E402

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
COLUMNS = ["file", "sha256", "group", "split", "verification", "boxes", "view", "distance_m", "lighting", "environment", "breed", "authorized_for_research",
           "reviewer", "reviewed_on", "label_state", "width", "height"]
VIEWS = ("side", "front", "angled", "overhead", "unknown")
SMALL_GROUP_TARGET = {0: 20, 1: 40, 2: 30, 3: 30, 4: 30, 5: 40, 6: 40, 7: 30}        # development recommendation per count bucket (7 = 7 or more)


# ------------------------------------------------------------------------------------------- pure helpers (unit-tested)
def count_bucket(n: int) -> int:
    return min(int(n), 7)


def assign_benchmark_splits(components: dict, val_fraction: float, seed: int) -> dict:
    """component -> 'val' | 'test'. Whole acquisition groups only; deterministic; shares approach the target by image count."""
    fractions = {"val": val_fraction, "test": 1 - val_fraction}
    return v2.assign_groups_to_splits(components, fractions, seed)


def labels_equal_proposal(label_text: str, proposal_text: str, tol: float = 1e-4) -> bool:
    """True when the 'verified' label file is (numerically) identical to the model proposal: a possible rubber stamp."""
    def rows(t):
        return sorted(tuple(round(float(v), 4) for v in ln.split()[1:5]) for ln in t.splitlines() if ln.strip())
    a, b = rows(label_text), rows(proposal_text)
    return len(a) == len(b) and all(all(abs(x - y) <= tol for x, y in zip(r1, r2)) for r1, r2 in zip(a, b))


def audit_rows(rows: list[dict], min_per_count: dict | None = None) -> dict:
    """Summary of the VERIFIED part of the benchmark only. Unverified images never contribute to any count."""
    ver = [r for r in rows if r["verification"] == "human_verified"]
    by_split = collections.defaultdict(lambda: collections.Counter())
    groups = collections.defaultdict(set)
    for r in ver:
        by_split[r["split"]][count_bucket(r["boxes"])] += 1
        groups[r["split"]].add(r["group"])
    problems = []
    group_splits = collections.defaultdict(set)
    for r in rows:
        group_splits[r["group"]].add(r["split"])
    problems += [f"group {g} spans {sorted(s)}" for g, s in group_splits.items() if len(s) > 1]
    shas = collections.defaultdict(set)
    for r in rows:
        shas[r["sha256"]].add(r["split"])
    problems += ["identical image bytes in both splits" for s in shas.values() if len(s) > 1]
    gaps = {}
    for split in ("val", "test"):
        for k, need in (min_per_count or SMALL_GROUP_TARGET).items():
            have = by_split[split].get(k, 0)
            if have < need:
                gaps[f"{split}/count{k if k < 7 else '7+'}"] = {"have": have, "recommended": need}
    return {"images_total": len(rows), "images_verified": len(ver), "images_unverified": len(rows) - len(ver),
            "verified_by_split_and_count": {s: {(str(k) if k < 7 else "7+"): v for k, v in sorted(c.items())} for s, c in by_split.items()},
            "independent_groups_verified": {s: len(g) for s, g in groups.items()},
            "views": dict(collections.Counter(r["view"] for r in ver)),
            "problems": problems, "below_recommended": gaps}


# ------------------------------------------------------------------------------------------- IO helpers
def read_manifest(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_manifest(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})


def read_metadata(path) -> dict:
    if not path:
        return {}
    with open(path, encoding="utf-8") as fh:
        return {r["file"]: r for r in csv.DictReader(fh)}


# ------------------------------------------------------------------------------------------- commands
def cmd_init(a) -> int:
    inbox, out = os.path.abspath(a.inbox), os.path.abspath(a.out)
    if os.path.exists(os.path.join(out, "manifest.csv")) and not a.force:
        print("manifest.csv already exists: the split is FROZEN. Use --force only before any labelling, and understand it re-draws the split.", file=sys.stderr)
        return 2
    meta = read_metadata(a.metadata)
    names = pc.list_images(inbox)
    if not names:
        print(f"no images in {inbox}", file=sys.stderr)
        return 2
    hashes, shas, info, skipped = {}, {}, {}, []
    for n in names:
        m = meta.get(n, {})
        if (m.get("authorized_for_research", "").strip().lower() or "no") not in ("yes", "true", "1", "y"):
            skipped.append(n)
            continue
        im = cv2.imread(os.path.join(inbox, n))
        if im is None:
            skipped.append(n)
            continue
        hashes[n] = pc.dhash(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
        shas[n] = v2.sha256_file(os.path.join(inbox, n))
        info[n] = (im.shape[1], im.shape[0])
    comps = v2.near_duplicate_components(hashes, a.hash_distance, shas)
    # a metadata `session` (same farm / visit / video) forces its photographs into one group even when they look different
    uf_extra = collections.defaultdict(list)
    for n in hashes:
        s = meta.get(n, {}).get("session", "").strip()
        if s:
            uf_extra[s].append(n)
    if uf_extra:
        uf = v2.UnionFind(sorted(hashes))
        for members in comps.values():
            for o in members[1:]:
                uf.union(members[0], o)
        for members in uf_extra.values():
            for o in members[1:]:
                uf.union(members[0], o)
        comps = uf.components()
    split_of = assign_benchmark_splits(comps, a.val_fraction, a.seed)
    comp_of = {n: c for c, ms in comps.items() for n in ms}
    os.makedirs(os.path.join(out, "images"), exist_ok=True)
    rows = []
    for n in sorted(hashes):
        shutil.copyfile(os.path.join(inbox, n), os.path.join(out, "images", n))
        m = meta.get(n, {})
        view = (m.get("view") or "unknown").lower()
        rows.append({"file": f"images/{n}", "sha256": shas[n], "group": f"S:{comp_of[n]}", "split": split_of[comp_of[n]], "verification": "unlabeled", "boxes": "",
                     "view": view if view in VIEWS else "unknown", "distance_m": m.get("distance_m", ""), "lighting": m.get("lighting", ""),
                     "environment": m.get("environment", ""), "breed": m.get("breed", ""), "authorized_for_research": "yes", "label_state": "none",
                     "width": info[n][0], "height": info[n][1]})
    write_manifest(os.path.join(out, "manifest.csv"), rows)
    v2.write_json(os.path.join(out, "split_freeze.json"), {"frozen_at": datetime.now().isoformat(timespec="seconds"), "seed": a.seed, "val_fraction": a.val_fraction,
                                                          "rule": "split by acquisition group before labelling; never change after labelling starts",
                                                          "groups": len(comps), "images": len(rows), "skipped_not_authorized_or_unreadable": skipped})
    print(json.dumps({"images": len(rows), "independent_groups": len(comps), "skipped": len(skipped),
                      "split_images": dict(collections.Counter(r["split"] for r in rows))}, indent=2))
    if skipped:
        print(f"{len(skipped)} image(s) skipped: not marked authorized_for_research=yes in the metadata file (or unreadable).")
    return 0


def run_detector(mode, cand, paths):
    from scan_cv import detector
    from scan_cv.config import ScanParams
    os.environ.pop("SCAN_DETECTOR_MODEL", None)
    os.environ.pop("CHICKEN_DETECTOR_MODEL", None)
    if mode == "candidate":
        os.environ["CHICKEN_DETECTOR_MODEL"] = "candidate"
        os.environ["CHICKEN_DETECTOR_CANDIDATE_PATH"] = os.path.abspath(cand)
    detector.reset()
    detector._get_model()
    if detector.model_info()["mode"] != mode:
        raise SystemExit(f"requested {mode}, active {detector.model_info()['mode']}")
    params = ScanParams()
    import dataclasses
    params = dataclasses.replace(params, min_confidence=0.25)           # a low threshold: it is better to give the annotator a few extra boxes to delete
    return {p: [(b["x1"], b["y1"], b["x2"], b["y2"]) for b in detector.detect(cv2.imread(p), params)] for p in paths}


def cmd_propose(a) -> int:
    out = os.path.abspath(a.out)
    rows = read_manifest(os.path.join(out, "manifest.csv"))
    paths = [os.path.join(out, r["file"]) for r in rows]
    props = run_detector(a.detector, a.candidate_path, paths)
    pdir = os.path.join(out, "proposals")
    os.makedirs(pdir, exist_ok=True)
    tasks, yolo_dir = [], os.path.join(pdir, "yolo")
    os.makedirs(yolo_dir, exist_ok=True)
    for r, p in zip(rows, paths):
        w, h = int(r["width"]), int(r["height"])
        stem = os.path.splitext(os.path.basename(r["file"]))[0]
        boxes = props[p]
        with open(os.path.join(yolo_dir, stem + ".txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(v2.xyxy_to_yolo_lines(boxes, w, h)) + "\n")
        tasks.append({"data": {"image": f"/data/local-files/?d={os.path.relpath(p, a.document_root).replace(os.sep, '/')}" if a.document_root else r["file"]},
                      "predictions": [{"model_version": f"UNVERIFIED-proposal-{a.detector}", "score": 0.0,
                                       "result": [{"id": f"{stem}-{i}", "type": "rectanglelabels", "from_name": "label", "to_name": "image", "original_width": w, "original_height": h,
                                                   "image_rotation": 0, "value": {"rotation": 0, "x": b[0] / w * 100, "y": b[1] / h * 100, "width": (b[2] - b[0]) / w * 100,
                                                                                   "height": (b[3] - b[1]) / h * 100, "rectanglelabels": ["chicken"]}}
                                                  for i, b in enumerate(boxes)]}]})
    v2.write_json(os.path.join(pdir, "label_studio_tasks_UNVERIFIED.json"), tasks)
    with open(os.path.join(pdir, "label_studio_config.xml"), "w", encoding="utf-8") as fh:
        fh.write('<View>\n  <Image name="image" value="$image"/>\n  <RectangleLabels name="label" toName="image">\n    <Label value="chicken"/>\n  </RectangleLabels>\n</View>\n')
    # CVAT "YOLO 1.1" import layout (verified from the CVAT docs): obj.data, obj.names, obj_train_data/<image>.txt, train.txt
    zpath = os.path.join(pdir, "cvat_yolo11_proposals_UNVERIFIED.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("obj.names", "chicken\n")
        z.writestr("obj.data", "classes = 1\nnames = obj.names\ntrain = train.txt\n")
        z.writestr("train.txt", "\n".join(f"obj_train_data/{os.path.basename(r['file'])}" for r in rows) + "\n")
        for r in rows:
            stem = os.path.splitext(os.path.basename(r["file"]))[0]
            z.write(os.path.join(yolo_dir, stem + ".txt"), f"obj_train_data/{stem}.txt")
    print(f"proposals for {len(rows)} images written to {pdir} (UNVERIFIED: never ground truth)")
    return 0


def cmd_finalize(a) -> int:
    out = os.path.abspath(a.out)
    rows = read_manifest(os.path.join(out, "manifest.csv"))
    log_path = os.path.join(out, "review_log.csv")
    if not os.path.exists(log_path):
        print("review_log.csv is missing. Columns: file,reviewer,reviewed_on,confirmed_unchanged_from_proposal (yes/no)", file=sys.stderr)
        return 2
    with open(log_path, encoding="utf-8") as fh:
        log = {r["file"]: r for r in csv.DictReader(fh)}
    exports = os.path.join(out, a.exports)
    os.makedirs(os.path.join(out, "labels"), exist_ok=True)
    flagged, verified = [], 0
    for r in rows:
        stem = os.path.splitext(os.path.basename(r["file"]))[0]
        exp = os.path.join(exports, stem + ".txt")
        rv = log.get(r["file"]) or log.get(os.path.basename(r["file"]))
        if not os.path.exists(exp) or not rv or not (rv.get("reviewer") or "").strip():
            continue                                                  # no export or nobody signed it: stays unverified
        text = open(exp, encoding="utf-8").read()
        prop = os.path.join(out, "proposals", "yolo", stem + ".txt")
        same = os.path.exists(prop) and labels_equal_proposal(text, open(prop, encoding="utf-8").read())
        if same and (rv.get("confirmed_unchanged_from_proposal") or "").strip().lower() not in ("yes", "y", "true"):
            flagged.append(r["file"])
            continue
        w, h = int(r["width"]), int(r["height"])
        boxes = v2.yolo_text_to_xyxy(text, w, h, keep_classes={0})
        shutil.copyfile(exp, os.path.join(out, "labels", stem + ".txt"))
        r.update({"verification": "human_verified", "boxes": len(boxes), "reviewer": rv["reviewer"].strip(), "reviewed_on": rv.get("reviewed_on", ""),
                  "label_state": "unchanged_from_proposal_confirmed" if same else "edited_by_human"})
        verified += 1
    write_manifest(os.path.join(out, "manifest.csv"), rows)
    print(json.dumps({"newly_verified": verified, "held_back_unchanged_from_proposal_without_confirmation": flagged}, indent=2))
    return 0


def cmd_audit(a) -> int:
    out = os.path.abspath(a.out)
    rep = audit_rows(read_manifest(os.path.join(out, "manifest.csv")))
    v2.write_json(os.path.join(out, "audit.json"), rep)
    print(json.dumps(rep, indent=2))
    if a.strict and (rep["problems"] or rep["below_recommended"]):
        return 1
    return 1 if rep["problems"] else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--inbox", required=True)
    i.add_argument("--out", default=os.path.join(BACKEND, "datasets", "smartphone_benchmark"))
    i.add_argument("--metadata", default="", help="CSV: file,authorized_for_research(yes/no),session,view,distance_m,lighting,environment,breed")
    i.add_argument("--val-fraction", type=float, default=0.5)
    i.add_argument("--hash-distance", type=int, default=6)
    i.add_argument("--seed", type=int, default=2026)
    i.add_argument("--force", action="store_true")
    p = sub.add_parser("propose")
    p.add_argument("--out", default=os.path.join(BACKEND, "datasets", "smartphone_benchmark"))
    p.add_argument("--detector", default="legacy", choices=["legacy", "candidate"])
    p.add_argument("--candidate-path", default="")
    p.add_argument("--document-root", default="", help="Label Studio local-files document root (images are served relative to it)")
    f = sub.add_parser("finalize")
    f.add_argument("--out", default=os.path.join(BACKEND, "datasets", "smartphone_benchmark"))
    f.add_argument("--exports", default="exports", help="folder (inside --out) with the YOLO label files exported from the annotation tool")
    u = sub.add_parser("audit")
    u.add_argument("--out", default=os.path.join(BACKEND, "datasets", "smartphone_benchmark"))
    u.add_argument("--strict", action="store_true", help="also fail when the recommended per-count minimums are not met")
    a = ap.parse_args()
    return {"init": cmd_init, "propose": cmd_propose, "finalize": cmd_finalize, "audit": cmd_audit}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
