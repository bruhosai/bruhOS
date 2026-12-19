from bruhos.body.perception import DEFAULT_HSV, ColorBlobDetector


def test_tuning_one_detector_does_not_retune_the_defaults():
    detector = ColorBlobDetector()
    detector.hsv["red"].append(((11, 120, 70), (19, 255, 255)))
    assert ((11, 120, 70), (19, 255, 255)) not in DEFAULT_HSV["red"]
    assert ((11, 120, 70), (19, 255, 255)) not in ColorBlobDetector().hsv["red"]


def test_detector_copies_caller_supplied_hsv():
    custom = {"red": [((0, 120, 70), (10, 255, 255))]}
    detector = ColorBlobDetector(hsv=custom)
    detector.hsv["red"].append(((170, 120, 70), (180, 255, 255)))
    assert len(custom["red"]) == 1
    custom["red"].append(((11, 120, 70), (19, 255, 255)))
    assert ((11, 120, 70), (19, 255, 255)) not in detector.hsv["red"]
