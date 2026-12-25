import pytest

from bruhos.schemas.obs import Detection, Observation


def test_find_prefers_finite_distance_over_nan_and_far_beyond_1e9():
    nan_det = Detection(label="block", color="red", bearing_deg=0.0, distance_m=float("nan"))
    near_det = Detection(label="block", color="red", bearing_deg=5.0, distance_m=0.45)
    obs = Observation(t=0.0, frame=1, objects=[nan_det, near_det])
    assert obs.find("red_block") is near_det


def test_find_prefers_finite_bearing_when_distances_missing():
    nan_bearing = Detection(label="ball", bearing_deg=float("nan"), distance_m=None)
    valid_bearing = Detection(label="ball", bearing_deg=-12.0, distance_m=None)
    obs = Observation(t=0.0, frame=1, objects=[nan_bearing, valid_bearing])
    assert obs.find("ball") is valid_bearing


def test_from_dict_accepts_null_nested_sections_and_rejects_bad_types():
    obs = Observation.from_dict({"t": 1.0, "frame": 2, "objects": None, "imu": None, "line": None})
    assert obs.objects == []
    assert not obs.imu.fallen
    assert not obs.line.visible
    with pytest.raises(TypeError):
        Observation.from_dict({"t": 1.0, "frame": 2, "imu": ["bad"]})
