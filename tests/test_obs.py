import pytest

from bruhos.schemas import Detection, Observation


@pytest.mark.parametrize("raw,wrapped", [
    (350.0, -10.0),    # compass-style: 350 deg left is 10 deg right
    (-350.0, 10.0),
    (370.0, 10.0),
    (720.0, 0.0),
    (180.0, -180.0),   # matches World.relative()'s [-180, 180) convention
    (-180.0, -180.0),
    (45.0, 45.0),
    (-0.1, -0.1),      # in-range values pass through untouched (no float drift)
])
def test_detection_bearing_wrapped_to_signed_range(raw, wrapped):
    assert Detection("block", "red", raw, 0.5).bearing_deg == wrapped


def test_observation_from_dict_wraps_bearing():
    obs = Observation.from_dict({"t": 0.0, "frame": 1, "objects": [
        {"label": "block", "color": "red", "bearing_deg": 355.0, "distance_m": 0.5}]})
    assert obs.objects[0].bearing_deg == -5.0
