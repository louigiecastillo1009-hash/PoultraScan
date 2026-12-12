import cv2
import numpy as np

from scan_cv import scale_region as sr

GREEN = (60, 255, 60)


def panel(fields, size=(600, 800)):
    img = np.full((*size, 3), 30, np.uint8)                       # dark scale housing
    for (x, y, w, h) in fields:
        cv2.rectangle(img, (x, y), (x + w, y + h), GREEN, -1)
    return img


def test_digital_display_with_weight_price_and_total_fields_is_found():
    img = panel([(100, 100, 160, 60), (350, 100, 160, 60), (350, 220, 160, 60)])
    region = sr.display_region(img)
    assert region and region["fields"] == 3
    x, y, w, h = region["box"]
    assert x <= 100 and y <= 100 and x + w >= 510 and y + h >= 280            # union covers all three fields
    assert region["field_long_side_px"] > 100


def test_weight_and_price_fields_are_separate_boxes_not_merged_into_one_number():
    boxes = sr.find_lcd_fields(panel([(100, 100, 160, 60), (350, 100, 160, 60)]))
    assert len(boxes) == 2 and abs(boxes[0][0] - boxes[1][0]) > 200


def test_analog_dial_and_plain_scenes_give_no_digital_region():
    dial = np.full((600, 800, 3), 200, np.uint8)
    cv2.circle(dial, (400, 300), 150, (20, 20, 20), 6)
    cv2.line(dial, (400, 300), (480, 240), (0, 0, 255), 4)
    assert sr.display_region(dial) is None and sr.find_lcd_fields(dial) == []


def test_a_lone_green_blob_is_not_enough_evidence():
    assert sr.display_region(panel([(100, 100, 160, 60)])) is None


def test_foliage_sized_green_areas_and_non_rectangles_are_rejected():
    big = panel([(0, 0, 700, 400)])                                              # far larger than an LCD field
    assert sr.find_lcd_fields(big) == []
    blob = np.full((600, 800, 3), 30, np.uint8)
    cv2.circle(blob, (300, 300), 40, GREEN, -1)                                  # round, not a 1.2-8 aspect rectangle
    assert sr.find_lcd_fields(blob) == []


def test_blank_display_removes_the_digits_for_prediction_inputs():
    img = panel([(100, 100, 160, 60), (350, 100, 160, 60)])
    region = sr.display_region(img)
    blank = sr.blank_display(img, region)
    assert not np.array_equal(blank, img)
    assert sr.find_lcd_fields(blank) == []                                       # nothing left to read
    assert np.array_equal(img[500:, :], blank[500:, :])                            # everything else untouched


def test_crop_is_upscaled_to_the_requested_minimum_width():
    img = panel([(100, 100, 160, 60), (350, 100, 160, 60)])
    crop = sr.crop_display(img, sr.display_region(img), min_width=900)
    assert crop.shape[1] >= 900


def test_empty_or_tiny_images_do_not_crash():
    assert sr.display_region(np.zeros((10, 10, 3), np.uint8)) is None
