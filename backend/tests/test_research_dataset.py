import copy
import os

import cv2
import numpy as np
import pytest

from services import research_dataset as rd
from services import research_regression as rr


def _jpg(path, seed=0, size=(60, 80)):
    img = (np.random.default_rng(seed).random((size[0], size[1], 3)) * 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img)
    with open(path, "wb") as fh:
        fh.write(buf.tobytes())


def test_missing_directory_is_a_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        rd.discover(str(tmp_path / "nope"))


def test_discovers_all_supported_extensions_and_ignores_others(tmp_path):
    for i, ext in enumerate((".jpg", ".jpeg", ".jfif", ".png")):
        img = (np.random.default_rng(i).random((40, 50, 3)) * 255).astype(np.uint8)
        ok, buf = cv2.imencode(".png" if ext == ".png" else ".jpg", img)
        (tmp_path / f"a{i}{ext}").write_bytes(buf.tobytes())
    (tmp_path / "notes.txt").write_text("x")
    found = rd.discover(str(tmp_path))
    assert len(found) == 4 and all(e["decodable"] for e in found)


def test_exact_duplicates_and_invalid_files_are_flagged_not_dropped(tmp_path):
    _jpg(tmp_path / "a.jpg", 1)
    (tmp_path / "b.jpg").write_bytes((tmp_path / "a.jpg").read_bytes())
    (tmp_path / "bad.jpg").write_bytes(b"not an image")
    found = {e["filename"]: e for e in rd.discover(str(tmp_path))}
    assert found["b.jpg"]["duplicate_of"] == found["a.jpg"]["sample_id"] and "EXACT_DUPLICATE" in found["b.jpg"]["exclusion_reason"]
    assert found["bad.jpg"]["exclusion_reason"] == "UNREADABLE_IMAGE"
    assert [e["filename"] for e in rd.unique(list(found.values()))] == ["a.jpg"]


def test_raw_photos_are_never_modified_and_reruns_are_stable(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    _jpg(raw / "a.jpg", 1)
    before = (raw / "a.jpg").read_bytes()
    first = rd.discover(str(raw))
    manifest = rd.write_manifest(str(tmp_path / "out" / "manifest.json"), str(raw), first)
    second = rd.discover(str(raw))
    assert (raw / "a.jpg").read_bytes() == before and first[0]["sample_id"] == second[0]["sample_id"]
    assert manifest["raw_dir"] == "raw" and str(tmp_path) not in str(manifest)      # no absolute private paths


def test_label_merge_preserves_existing_values_and_adds_new(tmp_path):
    existing = {"cw-1": {**{c: "" for c in rd.LABEL_COLUMNS}, "sample_id": "cw-1", "actual_kg": "1.2", "label_status": "VERIFIED"}}
    merged = rd.merge_labels(existing, [{"sample_id": "cw-1", "filename": "a.jpg", "checksum_sha256": "h", "exclusion_reason": None},
                                        {"sample_id": "cw-2", "filename": "b.jpg", "checksum_sha256": "h2", "exclusion_reason": None}])
    assert merged["cw-1"]["actual_kg"] == "1.2" and merged["cw-1"]["label_status"] == "VERIFIED"
    assert merged["cw-2"]["label_status"] == "PENDING_REVIEW"
    path = str(tmp_path / "labels.csv")
    rd.save_labels(path, merged)
    assert rd.load_labels(path)["cw-1"]["actual_kg"] == "1.2"


def test_price_consistency_uses_display_rounding_and_ignores_inactive_prices():
    ok = rd.price_consistency(1.468, 250.0, 367.0)
    assert ok["applicable"] and ok["consistent"] and ok["expected_total"] == 367.0
    assert rd.price_consistency(1.168, 250.0, 367.0)["consistent"] is False        # a misread digit is caught
    for unit, total in ((0, 0), (None, None), (250.0, 0)):
        assert rd.price_consistency(1.468, unit, total) == {"applicable": False, "consistent": None, "expected_total": None}


def test_label_unit_conversion():
    assert rd.label_kg("1.468", "kg") == 1.468 and rd.label_kg("1468", "g") == 1.468
    assert rd.label_kg("abc", "kg") is None and rd.label_kg("1.4", None) is None


# ---------------- regression ----------------

def _rows(n=10, seed=0, noise=0.05):
    rng = np.random.default_rng(seed)
    size = rng.uniform(0.2, 0.5, n)
    weight = 4.0 * size ** 1.5 * np.exp(rng.normal(0, noise, n))
    return [{"id": f"s{i}", "actual_kg": float(weight[i]), "size": float(size[i]), "noise_feat": float(rng.uniform(1, 2))}
            for i in range(n)]


def test_leakage_guard_rejects_target_like_features():
    for name in ("scale_weight", "actual_kg", "unit_price", "filename_num"):
        with pytest.raises(ValueError):
            rr.assert_no_leakage([name])
    rr.assert_no_leakage(["mask_area_frac", "aspect"])


def test_held_out_prediction_never_depends_on_its_own_label():
    rows = _rows()
    base = rr.loo_evaluate(rows, ["size"], "ridge")["predictions"]
    for victim in ("s3", "s7"):
        changed = copy.deepcopy(rows)
        for r in changed:
            if r["id"] == victim:
                r["actual_kg"] *= 5
        assert rr.loo_evaluate(changed, ["size"], "ridge")["predictions"][victim] == pytest.approx(base[victim])


def test_a_real_relationship_beats_the_mean_baseline_and_noise_does_not():
    rows = _rows(14)
    good = rr.loo_evaluate(rows, ["size"], "linear")["metrics"]["mape_pct"]
    mean = rr.loo_evaluate(rows, [], "mean")["metrics"]["mape_pct"]
    noise = rr.loo_evaluate(rows, ["noise_feat"], "linear")["metrics"]["mape_pct"]
    assert good < mean and noise > good


def test_missing_or_invalid_features_are_unsupported_not_zero_filled():
    rows = _rows()
    rows[2]["size"] = None
    rows[4]["size"] = 0
    out = rr.loo_evaluate(rows, ["size"], "ridge")
    assert out["n_unsupported"] == 2 and out["n_predicted"] == 8 and out["coverage"] == pytest.approx(0.8)
    assert "s2" not in out["predictions"] and "s4" not in out["predictions"]


def test_grouped_validation_keeps_one_chickens_photos_together():
    rows = _rows(8)
    groups = ["a", "a", "b", "b", "c", "c", "d", "d"]
    out = rr.loo_evaluate(rows, ["size"], "ridge", groups=groups)
    assert out["n_predicted"] == 8
    # photos of chicken "a" are predicted by a model fitted without BOTH of them
    changed = copy.deepcopy(rows)
    changed[1]["actual_kg"] *= 4                       # sibling photo's label changes ...
    assert rr.loo_evaluate(changed, ["size"], "ridge", groups=groups)["predictions"]["s0"] == pytest.approx(out["predictions"]["s0"])


def test_tiny_samples_return_no_metrics_instead_of_inventing_them():
    assert rr.loo_evaluate(_rows(2), ["size"], "ridge")["metrics"] is None
