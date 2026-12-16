from bruhos.body.eliza_bridge import to_detection


def test_range_below_planar_distance_floored_to_coordinates():
    # Coordinates place the box 2 m ahead; a 0.05 m range would make walk_toward
    # report "reached" (<= 0.1 m stop) without moving.
    d = to_detection({"label": "box", "x": 2.0, "y": 0.0, "distance": 0.05})
    assert d.distance_m == 2.0
    assert to_detection({"label": "box", "x": 3.0, "y": 4.0, "distance": 1.0}).distance_m == 5.0


def test_range_above_planar_distance_kept():
    # A 3D/sensor range legitimately exceeds the planar hypot.
    assert to_detection({"label": "box", "x": 2.0, "y": 0.0, "distance": 2.1}).distance_m == 2.1
    assert to_detection({"label": "box", "distance": 0.5}).distance_m == 0.5
    assert to_detection({"label": "red ball", "x": 1.0, "y": 1.0}).distance_m == 1.414
