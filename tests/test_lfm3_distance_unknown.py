from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner, _ask
from bruhos.schemas import Detection, Observation


def test_ask_omits_unknown_distance_instead_of_null():
    text = _ask([("red_block", None), ("box", 0.9)], "Pick up the red block.")
    assert '"distance_m": null' not in text
    assert '"name": "red_block"' in text
    assert '"distance_m": 0.9' in text


def test_user_content_omits_unknown_distance():
    obs = Observation(t=0.0, frame=0, objects=[Detection("block", "red", 0.0, None)])
    text = LFM3OmniPlanner().user_content("Pick up the red block.", obs)
    assert '"distance_m": null' not in text
    assert "red_block" in text
