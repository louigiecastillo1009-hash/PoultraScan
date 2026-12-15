"""Smartphone benchmark tooling: frozen group splits, authorization gate, proposals are never ground truth, the human-verification gate and the audit."""
import csv
import json
import os
import subprocess
import sys
import zipfile

import cv2
import numpy as np
import pytest

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "scripts")
sys.path.insert(0, SCRIPTS)
import smartphone_benchmark as sb  # noqa: E402

PY = sys.executable


def photo(seed, w=320, h=240):
    rng = np.random.RandomState(seed)
    return cv2.resize(rng.randint(0, 255, (6, 8, 3)).astype(np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)


def run(*args):
    return subprocess.run([PY, os.path.join(SCRIPTS, "smartphone_benchmark.py"), *args], capture_output=True, text=True, cwd=os.path.join(SCRIPTS, ".."))


@pytest.fixture
def bench(tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    meta = [["file", "authorized_for_research", "session", "view"]]
    for i in range(10):
        cv2.imwrite(str(inbox / f"p{i}.jpg"), photo(i * 101 + 7))
        meta.append([f"p{i}.jpg", "yes", "farmA-visit1" if i in (1, 2) else "", "side"])
    cv2.imwrite(str(inbox / "dup.jpg"), photo(7))                                   # same picture as p0
    meta.append(["dup.jpg", "yes", "", "side"])
    cv2.imwrite(str(inbox / "private.jpg"), photo(5555))
    meta.append(["private.jpg", "no", "", "front"])                                 # not authorised -> must be skipped
    with open(tmp_path / "meta.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(meta)
    out = tmp_path / "bench"
    r = run("init", "--inbox", str(inbox), "--out", str(out), "--metadata", str(tmp_path / "meta.csv"))
    assert r.returncode == 0, r.stdout + r.stderr
    return {"out": out, "inbox": inbox, "tmp": tmp_path}


def manifest(out):
    return list(csv.DictReader(open(out / "manifest.csv")))


def test_init_groups_duplicates_sessions_and_skips_unauthorized(bench):
    rows = manifest(bench["out"])
    files = {os.path.basename(r["file"]): r for r in rows}
    assert "private.jpg" not in files and not (bench["out"] / "images" / "private.jpg").exists()
    assert files["p0.jpg"]["group"] == files["dup.jpg"]["group"]                    # near-duplicates are one acquisition group
    assert files["p1.jpg"]["group"] == files["p2.jpg"]["group"]                     # same session id forces one group
    groups = {}
    for r in rows:
        groups.setdefault(r["group"], set()).add(r["split"])
    assert all(len(s) == 1 for s in groups.values())                               # a group is never in both splits
    assert all(r["verification"] == "unlabeled" and r["boxes"] == "" for r in rows)
    assert json.load(open(bench["out"] / "split_freeze.json"))["groups"] == len(groups)


def test_split_is_frozen(bench):
    again = run("init", "--inbox", str(bench["inbox"]), "--out", str(bench["out"]))
    assert again.returncode != 0 and "FROZEN" in again.stderr


def test_proposals_are_unverified_and_never_become_labels(bench):
    r = run("propose", "--out", str(bench["out"]), "--detector", "legacy")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (bench["out"] / "proposals" / "yolo").is_dir() and not (bench["out"] / "labels").exists()
    tasks = json.load(open(bench["out"] / "proposals" / "label_studio_tasks_UNVERIFIED.json"))
    assert all("UNVERIFIED" in t["predictions"][0]["model_version"] for t in tasks)
    with zipfile.ZipFile(bench["out"] / "proposals" / "cvat_yolo11_proposals_UNVERIFIED.zip") as z:
        names = set(z.namelist())
    assert {"obj.data", "obj.names", "train.txt"} <= names and any(n.startswith("obj_train_data/") for n in names)
    assert all(r["verification"] == "unlabeled" for r in manifest(bench["out"]))


def write_export(out, stem, text):
    (out / "exports").mkdir(exist_ok=True)
    (out / "exports" / f"{stem}.txt").write_text(text)


def write_log(out, entries):
    with open(out / "review_log.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "reviewer", "reviewed_on", "confirmed_unchanged_from_proposal"])
        w.writerows(entries)


def test_only_named_human_reviews_create_ground_truth(bench):
    out = bench["out"]
    write_export(out, "p0", "0 0.5 0.5 0.3 0.4\n")
    write_export(out, "p3", "0 0.2 0.2 0.1 0.1\n0 0.7 0.7 0.1 0.1\n")
    write_log(out, [["images/p0.jpg", "A. Reviewer", "2026-12-20", ""], ["images/p3.jpg", "", "", ""]])      # p3 has NO reviewer name
    assert run("finalize", "--out", str(out)).returncode == 0
    rows = {os.path.basename(r["file"]): r for r in manifest(out)}
    assert rows["p0.jpg"]["verification"] == "human_verified" and rows["p0.jpg"]["boxes"] == "1" and rows["p0.jpg"]["reviewer"] == "A. Reviewer"
    assert rows["p3.jpg"]["verification"] == "unlabeled"                            # exported but nobody signed: not ground truth
    assert (out / "labels" / "p0.txt").exists() and not (out / "labels" / "p3.txt").exists()


def test_rubber_stamped_proposals_are_held_back_unless_explicitly_confirmed(bench):
    out = bench["out"]
    (out / "proposals" / "yolo").mkdir(parents=True)
    (out / "proposals" / "yolo" / "p4.txt").write_text("0 0.5 0.5 0.3 0.4\n")
    (out / "proposals" / "yolo" / "p5.txt").write_text("0 0.5 0.5 0.3 0.4\n")
    write_export(out, "p4", "0 0.5 0.5 0.3 0.4\n")                                    # identical to the proposal
    write_export(out, "p5", "0 0.5 0.5 0.3 0.4\n")
    write_log(out, [["images/p4.jpg", "A. Reviewer", "2026-12-20", ""], ["images/p5.jpg", "A. Reviewer", "2026-12-20", "yes"]])
    r = run("finalize", "--out", str(out))
    assert "images/p4.jpg" in r.stdout
    rows = {os.path.basename(x["file"]): x for x in manifest(out)}
    assert rows["p4.jpg"]["verification"] == "unlabeled"
    assert rows["p5.jpg"]["verification"] == "human_verified" and rows["p5.jpg"]["label_state"] == "unchanged_from_proposal_confirmed"


def test_labels_equal_proposal_is_numeric_and_order_free():
    assert sb.labels_equal_proposal("0 0.5 0.5 0.2 0.2\n0 0.1 0.1 0.1 0.1\n", "0 0.1 0.1 0.1 0.1\n0 0.50001 0.5 0.2 0.2\n")
    assert not sb.labels_equal_proposal("0 0.5 0.5 0.2 0.2\n", "0 0.5 0.5 0.2 0.2\n0 0.1 0.1 0.1 0.1\n")


def test_audit_counts_only_verified_images_and_flags_leakage():
    rows = [{"file": "a", "sha256": "1", "group": "g1", "split": "val", "verification": "human_verified", "boxes": 6, "view": "side"},
            {"file": "b", "sha256": "2", "group": "g2", "split": "val", "verification": "unlabeled", "boxes": "", "view": "side"},
            {"file": "c", "sha256": "3", "group": "g3", "split": "test", "verification": "human_verified", "boxes": 9, "view": "front"}]
    rep = sb.audit_rows(rows)
    assert rep["images_verified"] == 2 and rep["images_unverified"] == 1
    assert rep["verified_by_split_and_count"] == {"val": {"6": 1}, "test": {"7+": 1}}
    assert rep["independent_groups_verified"] == {"val": 1, "test": 1}
    assert rep["below_recommended"]                                                # far below the development recommendation
    leak = rows + [{"file": "d", "sha256": "4", "group": "g1", "split": "test", "verification": "human_verified", "boxes": 1, "view": "side"}]
    assert any("g1" in p for p in sb.audit_rows(leak)["problems"])
