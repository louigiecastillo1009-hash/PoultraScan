"""Detector output-layout adapter. Synthetic tensors: proves decoding and refusal logic, not model accuracy."""
import numpy as np
import pytest

from scan_cv import output_adapter as oa


def rows():
    # two chickens and low-score filler: (cx, cy, w, h, score). Padded to 10 anchors so the shape is unambiguous (real N is 8400).
    base = np.array([[100, 120, 40, 60, 0.9], [300, 200, 50, 50, 0.7]], dtype=np.float32)
    return np.concatenate([base, np.zeros((8, 5), np.float32)])


def test_channels_first_is_the_legacy_layout():
    r = rows()
    out = r.T[None]                                      # (1, 5, 10)
    assert oa.describe(out.shape) == "channels_first"
    assert np.array_equal(oa.canonical_rows(np.repeat(out, 1, 0)), r)


def test_realistic_yolov8_shape_is_channels_first():
    assert oa.describe((1, 5, 8400)) == "channels_first"


def test_channels_last_is_transposed_to_the_same_rows():
    r = rows()
    assert oa.describe((1, 8400, 5)) == "channels_last"
    assert oa.describe(r[None].shape) == "channels_last"
    assert np.array_equal(oa.canonical_rows(r[None]), r)


def test_end_to_end_corner_boxes_become_centre_boxes():
    e2e = np.zeros((1, 300, 6), np.float32)
    e2e[0, 0] = [80, 90, 120, 150, 0.88, 0]              # x1 y1 x2 y2 score class
    e2e[0, 1] = [10, 10, 20, 20, 0.95, 1]                # a different class is ignored
    out = oa.canonical_rows(e2e)
    assert oa.describe(e2e.shape) == "end_to_end"
    live = out[out[:, 4] > 0]                             # unused rows carry score 0 and are dropped by the confidence filter
    assert np.allclose(live[0], [100, 120, 40, 60, 0.88]) and len(live) == 1


def test_multi_class_head_uses_the_requested_class_column():
    pred = np.zeros((1, 6, 12), np.float32)              # 4 + 2 classes, 12 anchors
    pred[0, :4, 0] = [50, 60, 20, 30]
    pred[0, 4, 0], pred[0, 5, 0] = 0.1, 0.8
    assert oa.canonical_rows(pred, class_index=1)[0, 4] == pytest.approx(0.8)
    assert oa.canonical_rows(pred, class_index=0)[0, 4] == pytest.approx(0.1)
    with pytest.raises(oa.UnsupportedOutput):
        oa.canonical_rows(pred, class_index=2)


@pytest.mark.parametrize("shape", [(1, 8400), (2, 5, 8400), (1, 5, "dyn"), (1, 3, 3), (1, 0, 5), (5, 8400)])
def test_unknown_shapes_are_refused_not_guessed(shape):
    with pytest.raises(oa.UnsupportedOutput):
        oa.describe(shape)
