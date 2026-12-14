"""Bridge perception must stay a compressed observation, however many entities arrive."""

import json

from bruhos.body.eliza_bridge import ElizaBridgeBody


def _body(entities):
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.frame = 0
    body.holding = None
    body.fall_deg = 55.0
    body.forward_sign = 1
    body._telemetry = {}
    body._entities = entities
    return body


def test_observe_caps_a_perception_entity_flood_to_the_nearest_objects():
    # Farthest first, so a plain truncation would drop the nearest target.
    entities = [{"label": f"block{i}", "x": float(5000 - i), "y": 0.0} for i in range(5000)]
    entities.append({"label": "red block", "x": 0.5, "y": 0.0})

    obs = _body(entities).observe()

    assert len(obs.objects) == 32
    assert obs.find("red_block") is not None
    assert max(o.distance_m for o in obs.objects) <= 32
    # The observation is copied into every trace step and planner prompt.
    assert len(json.dumps(obs.to_dict())) < 10_000


def test_observe_keeps_a_normal_scene_unchanged():
    entities = [
        {"label": "red ball", "x": 1.0, "y": 1.0, "confidence": 0.9},
        {"label": "box", "x": 2.0, "y": 0.0},
    ]

    obs = _body(entities).observe()

    assert [o.name for o in obs.objects] == ["red_ball", "box"]
