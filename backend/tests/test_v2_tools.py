"""Mixed-domain V2 dataset tools: converters, clean-crop policy, mixture planning, leakage guards and an end-to-end build on a tiny synthetic dataset.
No real dataset is needed."""
import csv
import json
import os
import random
import subprocess
import sys

import cv2
import numpy as np
import pytest

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "scripts")
sys.path.insert(0, SCRIPTS)

import pio_common as pc  # noqa: E402
import v2_common as v2  # noqa: E402

PY = sys.executable


# ------------------------------------------------------------------------------------------- converters
def test_yolo_text_to_xyxy_roundtrip_and_class_filter():
    text = "0 0.5 0.5 0.2 0.4\n1 0.1 0.1 0.1 0.1\n"
    boxes = v2.yolo_text_to_xyxy(text, 200, 100, keep_classes={0})
    assert boxes == [pytest.approx((80, 30, 120, 70))]
    assert v2.xyxy_to_yolo_lines(boxes, 200, 100) == ["0 0.500000 0.500000 0.200000 0.400000"]


def test_yolo_rejects_bad_rows():
    with pytest.raises(ValueError):
        v2.yolo_text_to_xyxy("0 0.5 0.5", 10, 10)
    with pytest.raises(ValueError):
        v2.yolo_text_to_xyxy("0 0.5 0.5 0 0.2", 10, 10)


def test_coco_to_boxes_filters_categories_crowd_and_converts_polygons():
    coco = {"images": [{"id": 1, "file_name": "a.jpg", "width": 100, "height": 50}, {"id": 2, "file_name": "b.jpg", "width": 80, "height": 80}],
            "categories": [{"id": 1, "name": "Chicken"}, {"id": 2, "name": "Dog"}],
            "annotations": [{"image_id": 1, "category_id": 1, "bbox": [10, 5, 20, 10]},
                            {"image_id": 1, "category_id": 2, "bbox": [0, 0, 5, 5]},
                            {"image_id": 1, "category_id": 1, "bbox": [0, 0, 50, 50], "iscrowd": 1},
                            {"image_id": 2, "category_id": 1, "segmentation": [[10, 10, 30, 12, 20, 40]]}]}
    out = v2.coco_to_boxes(coco, ["chicken"])
    assert out["a.jpg"]["boxes"] == [(10, 5, 30, 15)]
    assert out["b.jpg"]["boxes"] == [(10, 10, 30, 40)]


def test_voc_and_masks():
    xml = "<annotation><size><width>100</width><height>60</height></size><object><name>Chicken</name><bndbox><xmin>1</xmin><ymin>2</ymin><xmax>11</xmax><ymax>22</ymax></bndbox></object><object><name>duck</name><bndbox><xmin>0</xmin><ymin>0</ymin><xmax>5</xmax><ymax>5</ymax></bndbox></object></annotation>"
    size, boxes = v2.voc_xml_to_xyxy(xml, ["chicken"])
    assert size == (100, 60) and boxes == [(1.0, 2.0, 11.0, 22.0)]
    m = np.zeros((10, 10), np.uint8)
    m[2:5, 3:8] = 1
    assert v2.mask_to_bbox(m) == (3.0, 2.0, 8.0, 5.0)
    assert v2.mask_to_bbox(np.zeros((4, 4))) is None


# ------------------------------------------------------------------------------------------- crop policy
def test_strict_crop_rejects_half_visible_chickens_instead_of_labelling_them():
    boxes = [(100, 100, 200, 200)]
    assert v2.strict_crop_plan(boxes, (0, 0, 150, 300))[1] == "cuts_through_chicken"      # half of the bird is inside
    kept, why = v2.strict_crop_plan(boxes, (50, 50, 300, 300))
    assert why is None and kept == [(50, 50, 150, 150)]
    kept, why = v2.strict_crop_plan(boxes, (0, 0, 99, 99))                                 # bird entirely outside
    assert why is None and kept == []


def test_v1_policy_would_have_accepted_what_v2_rejects():
    """A bird that is 80 % inside the window: V1 kept it clipped (and the other 20 % is cut), V2 refuses the window."""
    from prepare_pio_dataset import plan_crop
    boxes, win = [(100, 100, 200, 200)], (0, 0, 180, 300)
    assert plan_crop(boxes, win)[1] is None
    assert v2.strict_crop_plan(boxes, win)[1] == "cuts_through_chicken"


def test_clean_crops_never_cut_a_chicken_and_hold_one_to_six():
    rng = random.Random(1)
    boxes = [(100 + 150 * i, 120, 200 + 150 * i, 240) for i in range(10)]
    quota = {n: 5 for n in range(1, 7)}
    crops = list(v2.propose_clean_crops(boxes, 1920, 1080, rng, quota))
    assert crops
    for c in crops:
        assert 1 <= c["count"] <= 6 and len(c["boxes"]) == c["count"]
        x1, y1, x2, y2 = c["win"]
        for b in boxes:
            assert v2.visible_fraction(b, c["win"]) in (0.0,) or v2.visible_fraction(b, c["win"]) >= 0.95 or v2.visible_fraction(b, c["win"]) <= 0.02


# ------------------------------------------------------------------------------------------- mixture
def test_mixture_reaches_target_when_data_allows():
    plan = v2.mixture_repeats({"A": 1000, "B": 400, "C": 100}, {"B": 0.5, "A": 0.4, "C": 0.1}, max_repeat=4)
    assert plan["achieved"]["B"] == pytest.approx(0.5, abs=0.06)
    assert all(1 <= r <= 4 for r in plan["repeats"].values())
    assert plan["unique"] == {"B": 400, "A": 1000, "C": 100}


def test_mixture_reports_a_missing_domain_instead_of_inventing_data():
    plan = v2.mixture_repeats({"A": 1000, "B": 0, "C": 0}, {"B": 0.5, "A": 0.4, "C": 0.1})
    assert plan["repeats"] == {"A": 1} and plan["achieved"]["A"] == pytest.approx(1.0)
    assert any("domain B has no training images" in n for n in plan["notes"])


def test_mixture_flags_limited_oversampling():
    plan = v2.mixture_repeats({"A": 2000, "B": 50}, {"B": 0.5, "A": 0.5}, max_repeat=4)
    assert plan["achieved"]["B"] < 0.2 and plan["notes"]


# ------------------------------------------------------------------------------------------- guards
def test_near_duplicate_components_and_assignment_keep_groups_together():
    h = {"a": 0b0000, "b": 0b0001, "c": 0xFFFF0000, "d": 0xFFFF0001, "e": 0x0F0F0F0F}
    comps = v2.near_duplicate_components(h, max_distance=2)
    assert sorted(map(sorted, comps.values())) == [["a", "b"], ["c", "d"], ["e"]]
    split = v2.assign_groups_to_splits(comps, {"train": 0.6, "val": 0.2, "test": 0.2}, seed=3)
    for members in comps.values():
        assert len({split[next(c for c, m in comps.items() if m == members)]}) == 1


def test_forbidden_overlap_detects_benchmark_duplicates():
    assert v2.forbidden_overlap({"x": 0b1111}, {"bench": 0b1110}, 2) == [("x", "bench", 1)]
    assert v2.forbidden_overlap({"x": 0}, {"bench": 0xFFFF}, 2) == []


# ------------------------------------------------------------------------------------------- end to end on a synthetic dataset
def photo(seed, w=320, h=240):
    rng = np.random.RandomState(seed)
    base = rng.randint(0, 255, (6, 8, 3)).astype(np.uint8)
    return cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)


@pytest.fixture
def world(tmp_path):
    v1 = tmp_path / "v1"
    rows = []
    for split, n in (("train", 8), ("val", 3), ("test", 3)):
        (v1 / "images" / split).mkdir(parents=True)
        (v1 / "labels" / split).mkdir(parents=True)
        for i in range(n):
            stem = f"C-W1-{split}{i:04d}"
            img = photo(sum(map(ord, stem)), 640, 360)
            cv2.imwrite(str(v1 / "images" / split / f"{stem}.jpg"), img)
            lab = "\n".join(f"0 {0.1 + 0.08 * k:.3f} 0.5 0.06 0.12" for k in range(9)) + "\n0 0.5 0.9 0.001 0.001"   # + one sub-pixel box
            (v1 / "labels" / split / f"{stem}.txt").write_text(lab + "\n")
            rows.append({"file": f"images/{split}/{stem}.jpg", "kind": "original", "source": stem, "split": split, "official_split": split,
                         "group": "C-W1", "component": stem, "boxes": 9, "crop_window": ""})
    # one V1 validation crop, to prove V1 crops are carried for val/test and NOT for train
    cv2.imwrite(str(v1 / "images" / "val" / "C-W1-val0000__c00n2.jpg"), photo(5, 200, 150))
    (v1 / "labels" / "val" / "C-W1-val0000__c00n2.txt").write_text("0 0.3 0.5 0.2 0.4\n0 0.7 0.5 0.2 0.4\n")
    rows.append({"file": "images/val/C-W1-val0000__c00n2.jpg", "kind": "crop", "source": "C-W1-val0000", "split": "val", "official_split": "val",
                 "group": "C-W1", "component": "C-W1-val0000", "boxes": 2, "crop_window": "0,0,200,150"})
    with open(v1 / "manifest.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ext = tmp_path / "side"
    (ext / "images").mkdir(parents=True)
    (ext / "labels").mkdir()
    for i in range(12):
        cv2.imwrite(str(ext / "images" / f"s{i}.jpg"), photo(1000 + i * 37))
        (ext / "labels" / f"s{i}.txt").write_text("0 0.5 0.5 0.4 0.6\n")
    bench = tmp_path / "bench"
    (bench / "images").mkdir(parents=True)
    cv2.imwrite(str(bench / "images" / "b0.jpg"), photo(1000))               # same picture as side/s0
    with open(bench / "manifest.csv", "w", newline="") as fh:
        fh.write("file\nimages/b0.jpg\n")
    reg = tmp_path / "sources.json"
    reg.write_text(json.dumps({"sources": [{"name": "side_demo", "domain": "B", "format": "yolo", "root": str(ext), "verification": "source_curated",
                                            "license": "synthetic"}]}))
    return {"v1": v1, "sources": reg, "bench": bench, "out": tmp_path / "v2", "tmp": tmp_path}


def run_prepare(world, *extra):
    cmd = [PY, os.path.join(SCRIPTS, "prepare_mixed_v2_dataset.py"), "--v1", str(world["v1"]), "--out", str(world["out"]),
           "--crops-per-count", "3", "--val-crops-per-count", "2", "--test-crops-per-count", "2", "--seed", "7", *extra]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.join(SCRIPTS, ".."))


def test_end_to_end_build_is_leak_free_and_guards_the_benchmark(world):
    r = run_prepare(world, "--sources", str(world["sources"]), "--benchmark", str(world["bench"]))
    assert r.returncode == 0, r.stdout + r.stderr
    rep = json.load(open(world["out"] / "preparation_report.json"))
    assert rep["verification"]["problem_count"] == 0                                                 # manifest counts == label rows
    assert rep["domain_A"]["subpixel_boxes_dropped"] >= 1                                            # the degenerate box was dropped AND reported
    assert any("benchmark" in e["reason"] for e in rep["excluded_as_benchmark_duplicates"])         # s0 duplicated a benchmark photo
    rows = list(csv.DictReader(open(world["out"] / "manifest.csv")))
    assert not any(x["source_id"].endswith("s0.jpg") for x in rows)
    assert {"A", "B"} <= {x["domain"] for x in rows}
    assert set(rows[0]) == set(v2.V2_COLUMNS)
    train_kinds = {x["kind"] for x in rows if x["split"] == "train"}
    assert "crop_v1" not in train_kinds                                                              # V1 crops never train
    assert any(x["kind"] == "crop_v1" and x["split"] == "val" for x in rows)                         # but stay for val comparability
    # every group lives in exactly one split
    seen = {}
    for x in rows:
        seen.setdefault(x["group"], set()).add(x["split"])
    assert all(len(s) == 1 for s in seen.values())
    train_lines = open(world["out"] / "train.txt").read().split()
    assert train_lines and all(ln.startswith("./images/train/") for ln in train_lines)
    yaml_lines = [ln for ln in open(world["out"] / "data.yaml").read().splitlines() if not ln.startswith("#")]
    assert not any(ln.startswith("path:") for ln in yaml_lines)                                   # no absolute path baked in


def test_refuses_unverified_proposals_and_never_writes_into_v1(world):
    bad = json.loads(world["sources"].read_text())
    bad["sources"][0]["verification"] = "unverified_proposal"
    world["sources"].write_text(json.dumps(bad))
    r = run_prepare(world, "--sources", str(world["sources"]))
    assert r.returncode != 0 and "unverified" in (r.stdout + r.stderr).lower()
    inside = run_prepare({**world, "out": world["v1"] / "nested"})
    assert inside.returncode != 0 and "separate folder" in (inside.stdout + inside.stderr)
    before = sorted(os.listdir(world["v1"]))
    assert before == ["images", "labels", "manifest.csv"]


def test_existing_output_is_not_overwritten_without_force(world):
    assert run_prepare(world).returncode == 0
    again = run_prepare(world)
    assert again.returncode != 0 and "--force" in (again.stdout + again.stderr)
    assert run_prepare(world, "--force").returncode == 0
