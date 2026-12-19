"""A detection must be findable by the exact name the observation advertises.

The eliza bridge joins multi-word entity labels with underscores
("red water bottle" -> label "water_bottle", color "red", name
"red_water_bottle"), and brains are told to target object names from the
observation. Observation.find() must resolve that name.
"""

from bruhos.body.eliza_bridge import to_detection
from bruhos.schemas import Detection, Observation


def test_bridge_multiword_entity_is_findable_by_its_advertised_name():
    d = to_detection({"label": "red water bottle", "x": 1.0, "y": 0.0})
    assert d.name == "red_water_bottle"
    obs = Observation(t=0.0, frame=1, objects=[d])
    assert obs.find(d.name) is d
    assert obs.find("water_bottle") is d
    assert obs.find("bottle") is d


def test_single_word_detection_still_matches_as_before():
    d = Detection(label="block", color="red")
    assert d.matches("red_block")
    assert d.matches("red")
    assert d.matches("block")
    assert not d.matches("blue_block")
    assert not d.matches("red_ball")
