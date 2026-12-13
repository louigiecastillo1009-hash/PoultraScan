"""The independent-evaluation tool: leakage guards, honest reporting, never trains. Fixtures are SYNTHETIC test data
written to a temp dir; they are not research measurements and are never saved to the dataset."""
import csv
import json

import pytest

from scripts import evaluate_unseen_fat_oil as ev


def _write(tmp_path, preds, meas):
    p, m = tmp_path / "p.jsonl", tmp_path / "m.csv"
    p.write_text("\n".join(json.dumps(r) for r in preds), encoding="utf-8")
    with open(m, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(meas[0]))
        w.writeheader()
        w.writerows(meas)
    return str(p), str(m)


def pred(cid, fat=170.0, oil=57.0, at="2026-01-01T10:00:00", **kw):
    return {"chicken_id": cid, "predicted_at": at, "model_version": "0.1.0-experimental", "prediction_method": "research_regression",
            "is_extrapolated": False, "raw_weight_kg": 1.962, "processed_weight_kg": 1.9, "estimated_fat_g": fat,
            "estimated_oil_g": oil, "estimated_oil_yield_pct": oil / fat * 100, "estimated_oil_ml": oil / 0.91, **kw}


def meas(cid, fat=162, oil=54, at="2026-01-05T10:00:00"):
    return {"chicken_id": cid, "measured_at": at, "live_weight_kg": 1.9, "collected_fat_g": fat, "extracted_oil_g": oil}


def test_a_saved_prediction_is_compared_with_the_actual_measurement(tmp_path):
    res = ev.evaluate(*[ev.load_predictions(_write(tmp_path, [pred("X1")], [meas("X1")])[0]),
                        ev.load_measurements(_write(tmp_path, [pred("X1")], [meas("X1")])[1])], trained_ids=[])
    assert res["independent_chickens_evaluated"] == 1 and res["coverage"] == 1.0
    assert res["fat"]["bias_signed"] == pytest.approx(8.0) and res["oil_mass"]["mae"] == pytest.approx(3.0)
    assert res["yield_pp"]["mae_pp"] == pytest.approx(abs(57 / 170 * 100 - 54 / 162 * 100))
    assert res["oil_volume"]["mape_pct"] == pytest.approx(abs(57 - 54) / 54 * 100)


def test_chickens_used_in_training_are_refused():
    ids = ev.training_ids()
    assert ids, "the shipped artifacts must record their training chickens"
    with pytest.raises(ev.EvaluationRefused, match="used to train"):
        ev.evaluate([pred(sorted(ids)[0])], [meas(sorted(ids)[0])])          # default = the real artifacts' training ids


def test_a_prediction_saved_after_the_measurement_is_refused():
    with pytest.raises(ev.EvaluationRefused, match="AFTER its measurement"):
        ev.evaluate([pred("X2", at="2026-02-01T00:00:00")], [meas("X2", at="2026-01-05T00:00:00")], trained_ids=[])


def test_duplicates_implausible_values_and_missing_columns_are_refused(tmp_path):
    with pytest.raises(ev.EvaluationRefused, match="duplicate"):
        ev.evaluate([pred("X3"), pred("X3")], [meas("X3")], trained_ids=[])
    with pytest.raises(ev.EvaluationRefused, match="implausible"):
        ev.evaluate([pred("X4")], [meas("X4", fat=100, oil=150)], trained_ids=[])
    bad = tmp_path / "bad.csv"
    bad.write_text("chicken_id,live_weight_kg\nX5,1.9\n", encoding="utf-8")
    with pytest.raises(ev.EvaluationRefused, match="missing columns"):
        ev.load_measurements(str(bad))


def test_unmeasured_and_unavailable_predictions_are_reported_not_silently_dropped():
    res = ev.evaluate([pred("A1"), pred("A2"), {"chicken_id": "A3", "status": "unavailable", "predicted_at": "2026-01-01T00:00:00",
                                                "model_version": "x", "estimated_oil_g": None}],
                      [meas("A1"), meas("A3")], trained_ids=[])
    assert res["pending_measurement"] == ["A2"] and res["unavailable_predictions"] == 1
    assert res["independent_chickens_evaluated"] == 1 and res["coverage"] == 0.5


def test_the_tool_never_trains_or_recomputes():
    import ast
    tree = ast.parse(open(ev.__file__, encoding="utf-8").read())
    called = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(tree) if isinstance(n, ast.Call)}
    assert not called & {"fit_ols", "fit_allometric", "fit_ridge", "build_artifact", "estimate_fat_oil", "leave_one_out"}


def test_cli_refuses_with_a_nonzero_exit_code(tmp_path, capsys):
    p, m = _write(tmp_path, [pred("X6", at="2026-03-01T00:00:00")], [meas("X6")])
    assert ev.main(["--predictions", p, "--measurements", m]) == 2
    assert "REFUSED" in capsys.readouterr().err
