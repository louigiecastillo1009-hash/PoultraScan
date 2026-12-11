"""Helpers used to inspect the Cobb Avian research download (software tests, not scientific results)."""
import numpy as np

from scripts.evaluate_cobb_feasibility import grouped_folds, metrics
from scripts.inventory_cobb_dataset import parse_stamp


def test_arabic_indic_timestamps_are_parsed():
    s = parse_stamp("IMG_٢٠٢٢٠٤٠١_١٦٥٨١٢.jpg")
    assert (s.year, s.month, s.day, s.hour, s.minute, s.second) == (2022, 4, 1, 16, 58, 12)
    assert parse_stamp("not_a_photo.jpg") is None


def test_grouped_folds_never_split_a_group():
    groups = np.array(list("aaabbbcccdddeee"))
    for train, test in grouped_folds(groups, 5):
        assert not set(groups[train]) & set(groups[test])


def test_metrics_perfect_and_mean_baseline():
    y = np.array([100.0, 200.0, 300.0])
    assert metrics(y, y)["MAE_g"] == 0 and metrics(y, y)["R2"] == 1
    assert abs(metrics(y, np.full(3, y.mean()))["R2"]) < 1e-9
