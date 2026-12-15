import json

from bruhos.brain.adapters.lfm3_omni import LFM3OmniPlanner
from bruhos.schemas import Detection, LineReading, Observation


def _obs_payload(planner, obs):
    text = planner.user_content("Pick up the block on your left.", obs)
    return json.loads(text.splitlines()[0].removeprefix("Observation: "))


def test_lfm_prompt_keeps_bearing_and_line_state():
    obs = Observation(
        t=0.0, frame=1,
        objects=[Detection("block", "red", bearing_deg=25.0, distance_m=0.6),
                 Detection("block", "blue", bearing_deg=-25.0, distance_m=0.6)],
        line=LineReading(visible=True, offset=0.3),
    )
    payload = _obs_payload(LFM3OmniPlanner(), obs)
    assert payload["objects"][0] == {"name": "red_block", "distance_m": 0.6, "bearing_deg": 25.0}
    assert payload["objects"][1]["bearing_deg"] == -25.0
    assert payload["line"] == {"visible": True, "offset": 0.3}
