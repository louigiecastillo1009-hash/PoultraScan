import csv
import json
import os

import numpy as np
import pytest

from scripts import benchmark_weight_models as bm
from scripts import extract_weight_labels as ew
from scripts import sync_research_dataset as sync
from services import research_collection as rc
from services import research_dataset as rd

FEATS = {f: 0.5 for f in rc.FEATURES}


def row(i, kg=1.5, source="scale", **kw):
    return {"id": f"rs{i}", "group_id": f"g{i}", "actual_kg": kg, "label_source": source, "ai_estimate_kg": 1.4, **FEATS, **kw}


# ------------------------------- label extraction: decimal point, price fields, unreadable -------------------------
def test_digits_match_corroborates_digits_but_never_rescales():
    assert ew.digits_match(1962.0, 1.962) and ew.digits_match(10.92, 1.092) and ew.digits_match(1.962, 1.962)
    assert not ew.digits_match(1.963, 1.962) and not ew.digits_match(None, 1.962) and not ew.digits_match(1962, 0)


def test_two_readers_verify_and_one_reader_stays_pending():
    assert ew.classify({"a": 1.962, "b": 1.962}, {}, "")["label_status"] == "VERIFIED"
    single = ew.classify({"a": 1.962}, {}, "")
    assert single["label_status"] == "PENDING_REVIEW" and single["actual_kg"] == 1.962


def test_conflicting_readers_are_ambiguous_with_no_label():
    out = ew.classify({"a": 1.962, "b": 1.692}, {}, "")
    assert out["label_status"] == "AMBIGUOUS" and out["actual_kg"] == ""


def test_unreadable_display_gets_no_label():
    out = ew.classify({}, {}, "")
    assert out["label_status"] == "UNREADABLE" and out["actual_kg"] == ""


def test_price_arithmetic_verifies_and_contradiction_blocks():
    good = ew.classify({"a": 1.468}, {"unit_price": "250.00", "total_price": "367.00"}, "")
    assert good["label_status"] == "VERIFIED" and "price_check_ok" in good["label_method"]
    bad = ew.classify({"a": 1.468}, {"unit_price": "250.00", "total_price": "999.00"}, "")
    assert bad["label_status"] == "AMBIGUOUS" and bad["actual_kg"] == ""
    zero = ew.classify({"a": 1.2}, {"unit_price": "0.00", "total_price": "0.00"}, "")        # inactive prices are ignored
    assert zero["label_status"] == "PENDING_REVIEW"


def test_interference_downgrades_a_verified_label():
    assert ew.classify({"a": 1.5, "b": 1.5}, {}, "hand_touching_chicken_head")["label_status"] == "POTENTIAL_INTERFERENCE"


# ------------------------------------------------ sync script --------------------------------------------------
def make_csv(rows):
    return rc.to_csv(rows)


def test_sync_writes_validated_dataset_and_is_up_to_date_on_rerun(tmp_path):
    text = make_csv([row(1), row(2, kg=2.0)])
    first = sync.sync_from_text(text, str(tmp_path), "api")
    assert first["status"] == "updated" and first["rows"] == 2
    assert (tmp_path / "approved_research.csv").read_text().splitlines()[0] == ",".join(rc.CSV_COLUMNS)
    assert sync.sync_from_text(text, str(tmp_path), "api")["status"] == "up_to_date"
    assert json.load(open(tmp_path / "approved_research.version.json"))["version"] == first["version"]


def test_sync_drops_duplicates_ai_labels_bad_units_and_bad_features(tmp_path):
    rows = [row(1), row(1), row(2, source="gemini"), row(3, kg=1615), row(4, kg=float("nan")), row(5, mask_area_frac=-1), row(6)]
    out = sync.sync_from_text(make_csv(rows), str(tmp_path), "api")
    assert out["rows"] == 2 and out["dropped"] == {"duplicate": 1, "bad_label": 2, "bad_feature": 1, "bad_source": 1}
    assert {r["id"] for r in csv.DictReader(open(tmp_path / "approved_research.csv"))} == {"rs1", "rs6"}


def test_unexpected_schema_never_overwrites_the_existing_dataset(tmp_path):
    sync.sync_from_text(make_csv([row(1)]), str(tmp_path), "api")
    before = (tmp_path / "approved_research.csv").read_text()
    with pytest.raises(sync.SyncError):
        sync.sync_from_text("a,b\n1,2\n", str(tmp_path), "api")
    assert (tmp_path / "approved_research.csv").read_text() == before


def test_atomic_write_leaves_no_partial_file_when_the_write_fails(tmp_path, monkeypatch):
    target = tmp_path / "approved_research.csv"
    target.write_text("OLD")
    monkeypatch.setattr(os, "replace", lambda *a: (_ for _ in ()).throw(OSError("disk")))
    with pytest.raises(OSError):
        sync.write_atomic(str(target), "NEW")
    assert target.read_text() == "OLD" and [p.name for p in tmp_path.iterdir()] == ["approved_research.csv"]


def test_api_failure_modes_are_reported_without_touching_files(monkeypatch, tmp_path):
    with pytest.raises(sync.SyncError, match="POULTRY_API_URL"):
        sync.fetch_api("", "")
    monkeypatch.delenv("POULTRY_API_URL", raising=False)
    assert sync.main(["--out-dir", str(tmp_path)]) == 1                         # missing config: exit 1, no crash
    assert not (tmp_path / "approved_research.csv").exists()
    assert sync.main(["--db"]) == 2


def test_synced_file_feeds_the_existing_regression_code(tmp_path):
    from services import research_regression as rr
    rows = [row(i, kg=kg, mask_area_frac=a) for i, (kg, a) in enumerate([(1.0, .05), (1.5, .08), (2.0, .11), (2.5, .14)], 1)]
    sync.sync_from_text(make_csv(rows), str(tmp_path), "api")
    loaded, _ = sync.validate_csv((tmp_path / "approved_research.csv").read_text())
    out = rr.loo_evaluate(loaded, ["mask_area_frac"], "linear", groups=[r["group_id"] for r in loaded])
    assert out["n_predicted"] == 4


def test_historical_photos_are_pending_candidates_never_approved(tmp_path):
    base = tmp_path / "cw"
    (base / "features").mkdir(parents=True)
    rd.save_labels(str(base / "labels.csv"), {"cw-1": {**{c: "" for c in rd.LABEL_COLUMNS}, "sample_id": "cw-1", "label_status": "VERIFIED", "actual_kg": "1.962"},
                                              "cw-2": {**{c: "" for c in rd.LABEL_COLUMNS}, "sample_id": "cw-2", "label_status": "PENDING_REVIEW", "actual_kg": "2.0"}})
    (base / "features" / "features.csv").write_text("sample_id,segmentation,mask_area_frac,mask_aspect\ncw-1,reliable,0.1,1.2\ncw-2,reliable,0.1,1.2\n")
    out = tmp_path / "cw" / "research"
    assert sync.write_historical(str(base), str(out)) == 1
    text = (out / "historical_pending.csv").read_text()
    assert "cw-1" in text and "cw-2" not in text and ",PENDING," in text and not (out / "approved_research.csv").exists()


# ----------------------------------------------- benchmark script ------------------------------------------------
def dataset_rows(n=6):
    return [{"id": f"s{i}", "actual_kg": 1.0 + 0.25 * i, "mask_area_frac": 0.05 + 0.02 * i, "mask_aspect": 1.2 + 0.05 * (i % 3),
             "depth_separation": 0.1 + 0.01 * i} for i in range(n)]


def test_offline_benchmark_runs_without_any_provider_and_reports_coverage_and_latency():
    results = {r["candidate"]: r for r in bm.run_offline(dataset_rows())}
    assert {"baseline_mean", "baseline_median", "linear_area", "ridge_area", "geometric_area_aspect", "depth_assisted_ridge"} <= set(results)
    for r in results.values():
        assert r["coverage"] == 1.0 and r["metrics"]["n"] == 6 and r["latency_s_total"] >= 0
        assert {"mae", "mape_pct", "rmse", "accuracy_score_pct", "max_abs_error_kg"} <= set(r["metrics"])
    assert results["linear_area"]["metrics"]["mape_pct"] < results["baseline_mean"]["metrics"]["mape_pct"]


def test_missing_feature_is_not_applicable_not_a_failed_prediction():
    rows = dataset_rows()
    for r in rows:
        del r["depth_separation"]
    entry = next(r for r in bm.run_offline(rows) if r["candidate"] == "depth_assisted_ridge")
    assert entry["status"] == "NOT_APPLICABLE" and entry["coverage"] == 0.0 and entry["metrics"] is None
    assert entry["feature_availability"]["depth_separation"] == 0


def test_too_few_samples_gives_no_fabricated_metrics():
    assert all(r["metrics"] is None for r in bm.run_offline(dataset_rows(2)))


def test_prompts_cannot_contain_the_label_or_the_scale():
    prompt = bm.build_prompt("depth_assisted_vision", {"mask_area_frac": 0.1, "mask_aspect": 1.4, "depth_separation": 0.2})
    bm.assert_prompt_leak_free(prompt, 1.615)
    for leaky in ("The scale shows 1.615 kg", "weight 1615 g", "unit price 250"):
        with pytest.raises(AssertionError):
            bm.assert_prompt_leak_free(leaky, 1.615)


def test_live_outcomes_keep_unavailable_failed_ok_and_not_applicable_apart(tmp_path):
    rows = dataset_rows(4)
    del rows[3]["depth_separation"]
    for r in rows:
        (tmp_path / f"{r['id']}.jpg").write_bytes(b"x")
    answers = iter([{"status": "OK", "kg": 1.1, "provider": "p", "model": "m"}, {"status": "UNAVAILABLE", "reason": "auth"},
                    {"status": "FAILED", "reason": "invalid"}, {"status": "OK", "kg": 1.9, "provider": "p", "model": "m"}] * 3)
    seen = []

    def fake(config, prompt, image):
        seen.append(prompt)
        return dict(next(answers))
    outcomes = bm.run_live(rows, str(tmp_path), fake)
    counts = {c: {s: sum(1 for o in per.values() if o["status"] == s) for s in ("OK", "UNAVAILABLE", "FAILED", "NOT_APPLICABLE")}
              for c, per in outcomes.items()}
    assert counts["depth_assisted_vision"]["NOT_APPLICABLE"] == 1
    summary = {r["candidate"]: r for r in bm.summarise_live(rows, outcomes)}
    first = summary["primary_vision_baseline"]
    assert first["counts"]["OK"] == 2 and first["counts"]["UNAVAILABLE"] == 1 and first["counts"]["FAILED"] == 1
    assert first["coverage"] == 0.5 and first["metrics"]["n"] == 2              # error metrics use OK rows only
    assert len(seen) == 11


def test_provider_exception_is_unavailable_not_a_crash(tmp_path):
    rows = dataset_rows(3)
    for r in rows:
        (tmp_path / f"{r['id']}.jpg").write_bytes(b"x")
    out = bm.run_live(rows, str(tmp_path), lambda *a: (_ for _ in ()).throw(ConnectionError("down")), configs=("primary_vision_baseline",))
    assert {o["status"] for o in out["primary_vision_baseline"].values()} == {"UNAVAILABLE"}


def test_missing_crop_file_is_not_applicable(tmp_path):
    out = bm.run_live(dataset_rows(2), str(tmp_path), lambda *a: {"status": "OK", "kg": 1}, configs=("primary_vision_baseline",))
    assert {o["status"] for o in out["primary_vision_baseline"].values()} == {"NOT_APPLICABLE"}


def _dataset_dir(tmp_path, n=5):
    base = tmp_path / "ds"
    (base / "features").mkdir(parents=True)
    (base / "results").mkdir()
    labels = {}
    lines = ["sample_id,segmentation,mask_area_frac,mask_aspect,depth_separation"]
    for i in range(n):
        sid = f"cw-{i}"
        labels[sid] = {**{c: "" for c in rd.LABEL_COLUMNS}, "sample_id": sid, "label_status": "VERIFIED", "actual_kg": str(1.0 + 0.3 * i)}
        lines.append(f"{sid},reliable,{0.05 + 0.03 * i},1.{i + 2},0.1")
    rd.save_labels(str(base / "labels.csv"), labels)
    (base / "features" / "features.csv").write_text("\n".join(lines) + "\n")
    return base


def test_benchmark_main_offline_writes_reports_and_marks_live_pending(tmp_path, capsys):
    base = _dataset_dir(tmp_path)
    assert bm.main(["--out", str(base)]) == 0
    summary = json.load(open(base / "results" / "benchmark.json"))
    live = [r for r in summary["results"] if r["kind"] == "live"]
    assert live and all(r["status"] == "PENDING" and r["metrics"] is None for r in live)
    assert (base / "results" / "benchmark.md").exists() and (base / "results" / "benchmark_per_chicken.csv").exists()


def test_benchmark_main_reports_missing_dataset_files_cleanly(tmp_path):
    assert bm.main(["--out", str(tmp_path / "nothing")]) == 2


def test_benchmark_counts_invalid_research_records_instead_of_using_them(tmp_path):
    base = _dataset_dir(tmp_path)
    good = [row(i, kg=1.0 + 0.2 * i, mask_area_frac=0.05 + 0.02 * i) for i in range(1, 5)]
    bad = [row(9, source="gemini"), row(10, kg=-1)]
    path = tmp_path / "approved.csv"
    path.write_text(rc.to_csv(good) + "\n".join(f"{b['id']},{b['group_id']},{b['actual_kg']},{b['label_source']},,0.5,0.5,0.5,0.5,0.5" for b in bad) + "\n")
    assert bm.main(["--out", str(base), "--accepted-csv", str(path)]) == 0
    summary = json.load(open(base / "results" / "benchmark.json"))
    assert summary["invalid_research_records"] == 2 and summary["eligible_n"] == 9


def test_numeric_coincidence_between_a_feature_and_the_label_is_not_a_leak():
    prompt = bm.build_prompt("feature_assisted_vision", {"mask_area_frac": 0.1, "mask_aspect": 1.25})
    bm.assert_prompt_leak_free(prompt, 1.25)                     # aspect 1.25 vs a 1.25 kg bird: harmless


def test_recorded_ai_estimate_is_scored_separately_from_the_label():
    rows = [{"id": "a", "actual_kg": 1.615, "ai_estimate_kg": 1.5}, {"id": "b", "actual_kg": 2.0, "ai_estimate_kg": 2.2}, {"id": "c", "actual_kg": 1.0}]
    r = bm.recorded_ai_baseline(rows)
    assert r["n_predicted"] == 2 and abs(r["coverage"] - 2 / 3) < 1e-9 and r["metrics"]["n"] == 2
    assert bm.recorded_ai_baseline([{"id": "x", "actual_kg": 1.0}])["metrics"] is None


def test_benchmark_never_lets_a_label_like_column_in(tmp_path):
    from services import research_regression as rr
    with pytest.raises(Exception):
        rr.assert_no_leakage(["mask_area_frac", "scale_weight_kg"])


def test_live_benchmark_with_no_providers_is_unavailable_not_failed(tmp_path, monkeypatch):
    monkeypatch.setenv("AI_AGENTS_ENABLED", "false")
    base = _dataset_dir(tmp_path)
    crops = base / "processed" / "chicken_crops"
    crops.mkdir(parents=True)
    for i in range(5):
        (crops / f"cw-{i}.jpg").write_bytes(b"x")
    assert bm.main(["--out", str(base), "--live"], estimator=lambda *a: {"status": "UNAVAILABLE", "reason": "no_provider_available"}) == 0
    live = [r for r in json.load(open(base / "results" / "benchmark.json"))["results"] if r["kind"] == "live"]
    assert all(r["counts"]["UNAVAILABLE"] + r["counts"]["NOT_APPLICABLE"] == 5 and r["counts"]["FAILED"] == 0 for r in live)
