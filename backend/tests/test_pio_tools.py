"""Dataset tooling for the PIO detector work: label validation, grouping, leakage-resistant splitting, crops.
Synthetic images and labels only (no PIO files needed), so these prove the TOOL LOGIC, not anything about the dataset."""
import argparse
import csv
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pio_common as pc  # noqa: E402
import prepare_pio_dataset as prep  # noqa: E402


# ----------------------------------------------------------------------------- labels
def test_valid_rows_parse():
    rep = pc.parse_label_text("0 0.5 0.5 0.2 0.3\n0 0.1 0.1 0.1 0.1\n")
    assert len(rep.rows) == 2 and rep.problems == []


@pytest.mark.parametrize("line,code", [
    ("1 0.5 0.5 0.2 0.3", "invalid_class"),
    ("0 0.5 0.5 0.0 0.3", "invalid_box_size"),
    ("0 1.5 0.5 0.2 0.3", "invalid_coordinates"),
    ("0 0.99 0.5 0.2 0.3", "box_outside_image"),
    ("0 a b c d", "non_numeric"),
    ("0 0.5 0.5 0.2", "unexpected_format"),
    ("0 0.1 0.1 0.2 0.2 0.3 0.3", "unexpected_format"),            # a segmentation polygon is not a detection box
    ("0 nan 0.5 0.2 0.3", "invalid_coordinates"),
])
def test_invalid_rows_are_reported_not_loaded(line, code):
    rep = pc.parse_label_text(line)
    assert rep.rows == [] and rep.problems[0][1] == code


def test_duplicate_boxes_are_counted_but_kept_visible():
    rep = pc.parse_label_text("0 0.5 0.5 0.2 0.3\n0 0.5 0.5 0.2 0.3\n")
    assert rep.duplicates == 1 and len(rep.rows) == 2


def test_class_mapping_is_enforced():
    assert pc.parse_label_text("2 0.5 0.5 0.2 0.3", allowed_classes=(0,)).problems[0][1] == "invalid_class"


def test_count_buckets_match_the_required_table():
    dist = pc.count_distribution([0, 1, 2, 6, 7, 10, 11, 20, 21, 50, 51, 400])
    assert dist == {"0": 1, "1": 1, "2": 1, "3": 0, "4": 0, "5": 0, "6": 1, "7-10": 2, "11-20": 2, "21-50": 2, ">50": 2}


def test_file_names_are_parsed_only_as_documented():
    assert pc.parse_stem("C-W3-0042")["environment"] == "commercial" and pc.parse_stem("C-W3-0042")["week"] == 3
    assert pc.parse_stem("P-W1-V0007")["environment"] == "prototype"
    assert pc.parse_stem("K-505")["documented"] is False               # undocumented prefix is reported, never guessed
    assert pc.parse_stem("5_2025_D02_20250124075509_frame39038")["environment"] == "test-2025"
    assert pc.source_stem("C-W1-0001__c02n3") == "C-W1-0001"


# ----------------------------------------------------------------------------- components and splits
def test_union_find_groups_transitively():
    uf = prep.UnionFind(["a", "b", "c", "d"])
    uf.union("a", "b"); uf.union("b", "c")
    comps = uf.components()
    assert sorted(map(sorted, comps.values())) == [["a", "b", "c"], ["d"]]


def test_near_duplicate_hashes_are_found():
    base = 0b1010_1010 << 8
    pairs = pc.near_duplicate_pairs({"x": base, "y": base ^ 1, "z": (1 << 63) | 12345}, max_distance=2)
    assert pairs == [("x", "y", 1)]


def test_assignment_never_splits_a_component_and_is_reproducible():
    comps = {f"c{i}": [f"c{i}_{j}" for j in range(1 + i % 4)] for i in range(40)}
    fractions = {"train": 0.7, "val": 0.15, "test": 0.15}
    a = prep.assign_components(comps, fractions, seed=3)
    assert a == prep.assign_components(comps, fractions, seed=3)
    assert a != prep.assign_components(comps, fractions, seed=4)
    assert set(a.values()) == {"train", "val", "test"} and set(a) == set(comps)


def test_a_giant_cluster_goes_to_train_instead_of_distorting_validation():
    comps = {"big": [f"b{i}" for i in range(60)], **{f"s{i}": [f"s{i}"] for i in range(40)}}
    assert prep.assign_components(comps, {"train": 0.7, "val": 0.15, "test": 0.15}, 1)["big"] == "train"


# ----------------------------------------------------------------------------- crops
def test_visible_fraction_and_policy():
    win = (0, 0, 100, 100)
    inside = (10, 10, 40, 40)
    assert prep.visible_fraction(inside, win) == 1.0
    kept, why = prep.plan_crop([inside], win)
    assert kept == [(10, 10, 40, 40)] and why is None
    # half inside: a visible but half-labelled chicken -> the whole window is rejected, never silently labelled
    assert prep.plan_crop([(80, 10, 120, 40)], win)[1] == "ambiguous_partial_chicken"
    # a sliver (<15%) is ignored rather than rejected
    kept, why = prep.plan_crop([inside, (96, 10, 140, 40)], win)
    assert why is None and len(kept) == 1
    # mostly inside: clipped to the window edge
    kept, why = prep.plan_crop([(75, 10, 105, 40)], win)
    assert why is None and kept == [(75, 10, 100, 40)]


def test_crop_labels_round_trip_to_normalised_yolo():
    lines = prep.to_label_lines([(10, 20, 50, 80)], 100, 200)
    cls, xc, yc, w, h = lines[0].split()
    assert (cls, float(xc), float(yc), float(w), float(h)) == ("0", 0.3, 0.25, 0.4, 0.3)
    assert pc.parse_label_text("\n".join(lines)).problems == []


def test_every_included_chicken_in_a_crop_is_labelled():
    import random
    boxes = [(100 + 70 * i, 100, 150 + 70 * i, 160) for i in range(12)]
    quota = {n: 5 for n in range(1, 7)}
    got = list(prep.propose_crops(boxes, 1000, 600, random.Random(1), quota, heights=(120, 200), aspects=(1.5,)))
    assert got
    for c in got:
        assert 1 <= c["count"] <= 6 and len(c["boxes"]) == c["count"]
        win = c["win"]
        in_window = [b for b in boxes if prep.visible_fraction(b, win) >= 0.15]
        assert len(in_window) == c["count"]                           # no visible, unlabelled chicken
        for x1, y1, x2, y2 in c["boxes"]:
            assert 0 <= x1 < x2 <= win[2] - win[0] and 0 <= y1 < y2 <= win[3] - win[1]


def test_crops_of_one_image_do_not_overlap_much_and_respect_quota():
    import random
    boxes = [(60 * i, 40 * j, 60 * i + 40, 40 * j + 30) for i in range(15) for j in range(10)]
    quota = {n: 2 for n in range(1, 7)}
    got = list(prep.propose_crops(boxes, 900, 400, random.Random(5), quota, heights=(90, 150), aspects=(1.3,)))
    for i, a in enumerate(got):
        for b in got[i + 1:]:
            assert prep.window_iou(a["win"], b["win"]) <= 0.3
    assert all(v >= 0 for v in quota.values())
    assert sum(1 for c in got if c["count"] == 1) <= 2


# ----------------------------------------------------------------------------- end to end on a tiny synthetic dataset
def _make_source(root, n_scenes=14, frames_per_scene=2, seed=0):
    rng = np.random.default_rng(seed)
    for split in ("train", "val"):
        os.makedirs(root / "data" / "images" / split)
        os.makedirs(root / "data" / "labels" / split)
    k = 0
    for scene in range(n_scenes):
        base = rng.integers(0, 255, (360, 640), dtype=np.uint8)
        for frame in range(frames_per_scene):
            img = cv2.cvtColor(np.clip(base.astype(int) + frame, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
            split = "train" if k % 3 else "val"          # near-identical frames deliberately land on BOTH official sides
            stem = f"C-W{1 + scene % 3}-{'V' if split == 'val' else ''}{k:04d}"
            cv2.imwrite(str(root / "data" / "images" / split / f"{stem}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 98])
            rows = [f"0 {0.1 + 0.08 * i:.4f} {0.3 + 0.1 * (i % 3):.4f} 0.06 0.08" for i in range(1 + scene % 9)]
            (root / "data" / "labels" / split / f"{stem}.txt").write_text("\n".join(rows) + "\n")
            k += 1
    os.makedirs(root / "Test 2025")
    cv2.imwrite(str(root / "Test 2025" / "5_2025_D02_20250124075509_frame1.jpg"), np.zeros((50, 50, 3), np.uint8))


def _args(source, out, seed=42, crops=True):
    return argparse.Namespace(source=str(source), out=str(out), seed=seed, hash_distance=6, val_fraction=0.2, test_fraction=0.2,
                              crops_per_count=3, no_crops=not crops, dry_run=False)


def test_prepare_end_to_end_isolation_and_reproducibility(tmp_path):
    src, out1, out2 = tmp_path / "PIO", tmp_path / "prepared" / "a", tmp_path / "prepared" / "b"
    _make_source(src)
    before = sorted(p.name for p in (src / "data" / "images" / "train").iterdir())
    r1 = prep.prepare(_args(src, out1))
    assert r1["verification"]["problem_count"] == 0
    assert r1["verification"]["no_source_image_in_two_splits"] and r1["verification"]["no_component_in_two_splits"]
    assert r1["official_split_components_that_mixed_train_and_val"] > 0          # the leakage the official split had
    assert (out1 / "data.yaml").read_text().count("0: chicken") == 1
    assert (out1 / "unlabeled_test_2025").is_dir() and not (out1 / "labels" / "test_2025").exists()
    assert sorted(p.name for p in (src / "data" / "images" / "train").iterdir()) == before   # source untouched

    prep.prepare(_args(src, out2))
    m1 = list(csv.DictReader(open(out1 / "manifest.csv")))
    m2 = list(csv.DictReader(open(out2 / "manifest.csv")))
    assert [(r["file"], r["split"], r["boxes"], r["crop_window"]) for r in m1] == [(r["file"], r["split"], r["boxes"], r["crop_window"]) for r in m2]

    # a crop always lives in its source image's split
    split_of = {r["source"]: r["split"] for r in m1 if r["kind"] == "original"}
    assert all(split_of[r["source"]] == r["split"] for r in m1 if r["kind"] == "crop")


def test_prepare_is_safe_to_rerun_and_refuses_foreign_or_nested_output(tmp_path):
    src, out = tmp_path / "PIO", tmp_path / "prepared" / "x"
    _make_source(src)
    prep.prepare(_args(src, out, crops=False))
    prep.prepare(_args(src, out, crops=False))                                    # rerun in place is fine
    foreign = tmp_path / "other"
    foreign.mkdir(); (foreign / "keep.txt").write_text("mine")
    with pytest.raises(SystemExit):
        prep.prepare(_args(src, foreign))
    assert (foreign / "keep.txt").read_text() == "mine"
    with pytest.raises(SystemExit):
        prep.prepare(_args(src, src / "data" / "prepared"))                       # inside the immutable source
