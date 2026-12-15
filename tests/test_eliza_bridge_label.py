from bruhos.body.eliza_bridge import to_detection


def test_snake_and_kebab_labels_split_color():
    for label in ("red ball", "red_ball", "red-ball", "Red_Ball"):
        d = to_detection({"label": label, "x": 1.0, "y": 0.0})
        assert (d.label, d.color, d.name) == ("ball", "red", "red_ball")
        assert d.matches("red") and d.matches("ball")


def test_missing_or_none_label_defaults_to_object():
    for entity in ({"x": 1.0, "y": 0.0}, {"label": None, "x": 1.0, "y": 0.0},
                   {"label": "  ", "x": 1.0, "y": 0.0}):
        assert to_detection(entity).label == "object"
