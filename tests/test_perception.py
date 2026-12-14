from bruhos.body.perception import DEFAULT_HSV, ColorBlobDetector


def test_detector_hsv_tuning_does_not_leak_to_other_detectors_or_default():
    tuned = ColorBlobDetector()
    tuned.hsv["red"].append(((0, 0, 0), (180, 255, 255)))

    assert len(ColorBlobDetector().hsv["red"]) == len(DEFAULT_HSV["red"])


def test_detector_owns_caller_supplied_hsv_table():
    table = {"red": [((0, 120, 70), (10, 255, 255))]}
    detector = ColorBlobDetector(hsv=table)
    detector.hsv["red"].append(((170, 120, 70), (180, 255, 255)))

    assert len(table["red"]) == 1
