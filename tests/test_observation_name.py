import pytest

from bruhos.schemas import Detection, Observation


def test_from_dict_rejects_name_that_disagrees_with_label_and_color():
    record = {
        "t": 0.0,
        "frame": 1,
        "objects": [{"label": "ball", "color": "yellow", "name": "red_block"}],
    }
    with pytest.raises(ValueError, match="does not match"):
        Observation.from_dict(record)


def test_from_dict_round_trips_consistent_name():
    obs = Observation(t=0.0, frame=1, objects=[Detection("block", "red")])
    loaded = Observation.from_dict(obs.to_dict())
    assert [o.name for o in loaded.objects] == ["red_block"]


def test_from_dict_accepts_record_without_name():
    record = {"t": 0.0, "frame": 1, "objects": [{"label": "box"}]}
    loaded = Observation.from_dict(record)
    assert [o.name for o in loaded.objects] == ["box"]
