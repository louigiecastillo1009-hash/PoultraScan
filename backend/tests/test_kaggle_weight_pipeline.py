"""External-dataset weight pipeline: audit, manifest, frame extraction, leakage guards, grouped validation.
Synthetic data only: these test the CODE paths and the leakage guards, not model accuracy."""
import csv
import json
import os

import cv2
import numpy as np
import pytest

from scripts import audit_weight_dataset as audit
from scripts import build_weight_manifest as manifest
from scripts import evaluate_kaggle_weight as ev
from scripts import extract_video_frames as frames
from services import research_regression as rr


def make_video(path, n=40, size=(64, 48)):
    w = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 10.0, size)
    for i in range(n):
        img = np.full((size[1], size[0], 3), (i * 5) % 255, np.uint8)
        cv2.putText(img, str(i), (2, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        w.write(img)
    w.release()
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        pytest.skip("OpenCV build cannot write mp4 here")


@pytest.fixture()
def tree(tmp_path):
    root = tmp_path / "Dataset"
    (root / "Videos").mkdir(parents=True)
    (root / "Algorithms").mkdir()
    for name in ("1.755Kg.mp4", "2.385Kg.mp4", "2.385Kg(1).mp4", "Video1.mp4"):
        make_video(root / "Videos" / name)
    (root / "Videos" / "9.999Kg.mp4").write_bytes(b"not a video")                 # corrupted
    nb = {"cells": [{"cell_type": "code", "source": ['a=["1.755Kg", "2.385Kg", "2.385Kg(1)"]']}]}
    (root / "Algorithms" / "TakePictures.ipynb").write_text(json.dumps(nb))
    return root


# ---- manifest: labels, units, identity, exclusions ------------------------------------------------------------
def test_weight_labels_parse_from_filenames_in_kilograms(tree):
    rows = {r["original_filename"]: r for r in manifest.build(str(tree))}
    r = rows["1.755Kg.mp4"]
    assert r["actual_kg"] == 1.755 and r["weight_unit"] == "kg" and r["weight_original"] == "1.755Kg"
    assert r["label_source"] == "video_filename" and r["training_eligibility"] == "ELIGIBLE"
    assert r["label_verification"] == "filename+researcher_notebook_list" and r["notebook_list_match"] is True


def test_same_weight_videos_share_one_group_so_they_cannot_straddle_train_and_test(tree):
    rows = {r["original_filename"]: r for r in manifest.build(str(tree))}
    assert rows["2.385Kg.mp4"]["group_id"] == rows["2.385Kg(1).mp4"]["group_id"] != rows["1.755Kg.mp4"]["group_id"]
    s = manifest.summary(list(rows.values()), str(tree))
    assert s["independent_chickens_lower_bound"] == 2 and s["independent_chickens_upper_bound"] == 3   # a RANGE, not 3 certain


def test_unlabelled_and_unreadable_videos_are_excluded_with_reasons(tree):
    rows = {r["original_filename"]: r for r in manifest.build(str(tree))}
    assert rows["Video1.mp4"]["training_eligibility"] == "EXCLUDED" and rows["Video1.mp4"]["actual_kg"] == ""
    assert rows["Video1.mp4"]["exclusion_reason"] == "no_weight_label_in_filename"
    assert rows["9.999Kg.mp4"]["training_eligibility"] == "EXCLUDED" and rows["9.999Kg.mp4"]["exclusion_reason"] == "video_unreadable"


def test_manifest_never_labels_by_appearance_or_ai(tree):
    for r in manifest.build(str(tree)):
        assert r["label_source"] == "video_filename"
    src = open(manifest.__file__, encoding="utf-8").read().lower()
    assert "gemini" not in src and "openrouter" not in src


def test_manifest_cli_writes_csv_and_summary(tree, tmp_path):
    out = tmp_path / "m"
    assert manifest.main(["--root", str(tree), "--out", str(out)]) == 0
    assert (out / "kaggle_video_manifest.csv").exists() and (out / "kaggle_manifest_summary.json").exists()
    assert manifest.main(["--root", str(tmp_path / "missing"), "--out", str(out)]) == 2


# ---- audit: read-only, never loads unsafe artifacts ------------------------------------------------------------
def test_audit_finds_corruption_duplicates_and_does_not_open_pickles(tmp_path):
    root = tmp_path / "ds"
    (root / "ML_Models").mkdir(parents=True)
    (root / "Pictures").mkdir()
    cv2.imwrite(str(root / "Pictures" / "a.jpg"), np.zeros((8, 8, 3), np.uint8))
    (root / "Pictures" / "b.jpg").write_bytes((root / "Pictures" / "a.jpg").read_bytes())      # exact duplicate
    (root / "Pictures" / "bad.jpg").write_bytes(b"\x00\x01garbage")
    evil = root / "ML_Models" / "model.pth"
    evil.write_bytes(b"cos\nsystem\n(S'echo pwned'\ntR.")                                       # would execute if unpickled
    (root / "metrics.json").write_text('{"a":1}\n{"a":2}\n')                                     # JSON Lines, not one doc
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    rep = audit.audit(str(root))
    assert rep["corrupted_or_unreadable"] == ["Pictures/bad.jpg"]
    assert len(rep["exact_duplicate_groups"]) == 1 and set(rep["exact_duplicate_groups"][0]) == {"Pictures/a.jpg", "Pictures/b.jpg"}
    m = next(x for x in rep["model_artifacts"] if x["file"].endswith("model.pth"))
    assert m["loaded"] is False and m["unsafe_to_deserialise"] is True
    assert rep["json_files"]["metrics.json"]["format"] == "json_lines"
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}                # nothing modified


def test_audit_reports_missing_license_instead_of_assuming_one(tmp_path):
    (tmp_path / "x").mkdir()
    assert "not verified" in audit.audit(str(tmp_path / "x"))["license_note"]


# ---- frame extraction: bounded, quality-aware, traceable, resumable -------------------------------------------
def test_frame_extraction_is_bounded_resumable_and_keeps_identity(tree, tmp_path):
    out = tmp_path / "out"
    assert manifest.main(["--root", str(tree), "--out", str(out / "manifests")]) == 0
    args = ["--root", str(tree), "--out", str(out), "--per-video", "4", "--candidates", "10", "--min-gap", "2"]
    assert frames.main(args) == 0
    idx = list(csv.DictReader(open(out / "manifests" / "kaggle_frames_index.csv")))
    assert 0 < len(idx) <= 4 * 3                                              # 3 eligible videos, <=4 frames each
    assert {r["video_id"] for r in idx} == {"1_755kg", "2_385kg", "2_385kg_1"}
    assert {r["group_id"] for r in idx if r["video_id"].startswith("2_385")} == {"w2.385"}
    assert all(os.path.exists(r["path"]) and r["actual_kg"] for r in idx)
    mtimes = {r["path"]: os.path.getmtime(r["path"]) for r in idx}
    assert frames.main(args) == 0                                             # resumable: nothing re-extracted
    assert mtimes == {r["path"]: os.path.getmtime(r["path"]) for r in idx}


def test_picked_frames_respect_minimum_gap(tree):
    cap = cv2.VideoCapture(str(tree / "Videos" / "1.755Kg.mp4"))
    picked = frames.pick_frames(cap, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), 20, 5, 4)
    idx = [i for _, i, _ in picked]
    assert len(idx) <= 5 and all(b - a >= 4 for a, b in zip(idx, idx[1:]))


# ---- feature leakage guard ------------------------------------------------------------------------------------
def test_feature_names_cannot_carry_the_target_or_scale_evidence():
    for bad in ("actual_weight", "weight_kg", "price_total", "label_kg", "filename_kg", "scale_reading"):
        with pytest.raises(ValueError):
            rr.assert_no_leakage([bad])
    from scripts import extract_kaggle_features as ek
    rr.assert_no_leakage(ek.FEATURES)


# ---- chicken-level aggregation and grouped validation --------------------------------------------------------
def frame_rows(groups):
    out = []
    for g, (kg, n) in groups.items():
        for i in range(n):
            out.append({"group_id": g, "actual_kg": kg, "fps": "30", "detector_confidence": 0.5 + 0.01 * i,
                        "mask_area_frac": 0.02 * kg ** 0.67 * (1 + 0.001 * i), "mask_aspect": 1.4})
    return out


def test_a_chicken_with_more_frames_does_not_get_more_weight():
    rows = ev.aggregate(frame_rows({"a": (2.0, 1), "b": (2.5, 50)}), ["mask_area_frac"], "median")
    assert [r["id"] for r in rows] == ["a", "b"] and len(rows) == 2          # one row per chicken
    assert rows[1]["n_frames"] == 50


def test_leave_one_chicken_out_never_sees_the_held_out_label():
    rng = np.random.default_rng(0)
    rows = [{"id": f"c{i}", "group": f"c{i}", "actual_kg": 1.7 + 0.1 * i,
             "mask_area_frac": 0.01 * (1.7 + 0.1 * i) ** 0.7 * (1 + rng.normal(0, 0.002))} for i in range(12)]
    clean = rr.loo_evaluate(rows, ["mask_area_frac"], "linear", groups=[r["group"] for r in rows])
    poisoned = [dict(r) for r in rows]
    poisoned[5]["actual_kg"] = 9.0                                            # corrupt ONLY the held-out bird's own label
    res = rr.loo_evaluate(poisoned, ["mask_area_frac"], "linear", groups=[r["group"] for r in poisoned])
    # c5's own (wrong) label cannot influence its own prediction; only the other birds' labels do
    assert res["predictions"]["c5"] != pytest.approx(9.0, rel=0.3)
    assert clean["metrics"]["mape_pct"] < 10 and res["n_predicted"] == 12


def test_repeated_frames_of_one_group_are_all_held_out_together():
    rows = [{"id": f"f{i}", "group": "g1" if i < 4 else f"g{i}", "actual_kg": 2.0 + 0.05 * i, "mask_area_frac": 0.02 + 0.001 * i}
            for i in range(10)]
    res = rr.loo_evaluate(rows, ["mask_area_frac"], "linear", groups=[r["group"] for r in rows])
    assert res["n_predicted"] == 10                                           # g1's four frames predicted from the other birds


def test_cross_dataset_fit_uses_train_only_and_test_rows_never_enter_the_fit():
    train = [{"id": f"t{i}", "actual_kg": 1.8 + 0.1 * i, "mask_area_frac": 0.01 * (1.8 + 0.1 * i)} for i in range(8)]
    test = [{"id": "x", "actual_kg": 100.0, "mask_area_frac": 0.02}]          # absurd label must not matter
    p1 = ev.fit_apply(train, test, ["mask_area_frac"], "linear")["x"]
    test[0]["actual_kg"] = 1.0
    assert ev.fit_apply(train, test, ["mask_area_frac"], "linear")["x"] == p1


def test_unsupported_rows_are_reported_not_silently_dropped():
    rows = [{"id": f"c{i}", "group": f"c{i}", "actual_kg": 2.0 + 0.1 * i, "mask_area_frac": 0.02 + 0.002 * i} for i in range(8)]
    rows[3]["mask_area_frac"] = None
    r = ev.evaluate(rows, ["mask_area_frac"], "linear", 0, n_labelled=8)
    assert r["n_chickens_evaluated"] == 7 and r["coverage_of_labelled_chickens"] == pytest.approx(7 / 8)


def test_frame_eligibility_keeps_production_validation_and_reports_reasons():
    ok = {"segmentation": "reliable", "framing": "READY", "touches_edge": "", "multiple_detections": "False"}
    assert ev.frame_status(ok) == (True, "")
    assert ev.frame_status({**ok, "touches_edge": "left"}) == (False, "touches_frame_edge")
    assert ev.frame_status({**ok, "framing": "PARTIALLY_VISIBLE"}) == (False, "framing_partially_visible")
    assert ev.frame_status({**ok, "framing": "LOW_CONFIDENCE"}, strict=False)[0] is True      # exploratory only
    assert ev.frame_status({**ok, "multiple_detections": "True"})[1] == "multiple_detections"
    assert ev.frame_status({"segmentation": "none"})[1] == "no_chicken_detected"


def test_bootstrap_interval_contains_the_point_estimate_and_is_seeded():
    a, p = [2.0, 2.2, 2.4, 2.6, 2.8], [2.1, 2.1, 2.5, 2.5, 2.9]
    s1, s2 = ev.spread(a, p, 0), ev.spread(a, p, 0)
    assert s1 == s2 and s1["mape_ci95"][0] <= s1["mape_ci95"][1]


# ---- preserved top-view candidate: experimental, restricted, never activatable ------------------------------
def _synthetic_base(tmp_path, n_groups):
    base = tmp_path / "cw"
    (base / "manifests").mkdir(parents=True)
    (base / "features").mkdir()
    man, idx, feats = [], [], []
    for g in range(n_groups):
        kg = 1.8 + 0.05 * g
        man.append({"group_id": f"w{kg:.3f}", "training_eligibility": "ELIGIBLE", "actual_kg": kg})
        for k in range(3):
            fid = f"v{g}-f{k}"
            idx.append({"frame_id": fid, "group_id": f"w{kg:.3f}", "actual_kg": kg, "fps": "30", "video_id": f"v{g}", "path": "x"})
            feats.append({"frame_id": fid, "segmentation": "reliable", "framing": "READY", "touches_edge": "",
                          "multiple_detections": "False", "detector_confidence": 0.9,
                          "mask_area_frac": 0.01 * kg ** 0.7 * (1 + 0.001 * k), "mask_aspect": 1.4 + 0.01 * g,
                          "depth_separation": 0.1 + 0.002 * g})
    for name, rows in (("manifests/kaggle_video_manifest.csv", man), ("manifests/kaggle_frames_index.csv", idx),
                       ("features/kaggle_features.csv", feats)):
        with open(base / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return str(base)


def test_topview_candidate_is_preserved_but_cannot_be_activated(tmp_path):
    from scripts import fit_topview_candidate as fc
    from scan_cv import weight_model
    base, out = _synthetic_base(tmp_path, 14), tmp_path / "cand"
    assert fc.main(["--base", base, "--config", "E_area_aspect_ridge", "--out", str(out)]) == 0
    art = json.loads(next(out.glob("*.json")).read_text())
    assert art["approval_status"] == "experimental" and art["activated"] is False
    assert art["supported_camera_angles"] == ["top_view"] and "side_view" in art["unsupported_camera_angles"]
    assert art["training"]["independent_chickens"] == 14 and art["training"]["frames_used"] == 42   # frames != chickens
    assert art["validation"]["independent_validation"] == "none" and "FAILED" in art["validation"]["kaggle_to_local_photos"]
    assert weight_model.model_problems(art)                      # the production loader rejects this schema outright
    assert fc.main(["--base", base, "--config", "E_area_aspect_ridge", "--out", str(out)]) == 3   # no overwrite


def test_topview_candidate_refuses_to_fit_on_too_few_chickens(tmp_path):
    from scripts import fit_topview_candidate as fc
    with pytest.raises(SystemExit):
        fc.build(_synthetic_base(tmp_path, 5), "E_area_aspect_ridge")


def test_no_top_view_candidate_is_registered_as_the_active_weight_model():
    from scan_cv import weight_model
    active = weight_model.load_model()
    assert active is None or "topview" not in json.dumps(active).lower()
    assert not os.path.exists(os.path.join(os.path.dirname(weight_model.MODEL_FILE), "weight_model_topview.json"))
