from bruhos.body.eliza_bridge import to_detection
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _targets(instruction):
    plan = RulesPlanner().plan(instruction, Observation(t=0.0, frame=0), [])
    return [c.args["target"] for c in plan if "target" in c.args]


def test_pink_target_keeps_its_color():
    # The eliza bridge emits pink detections (COLORS in eliza_bridge.py), so the
    # offline planner must not drop the color and target any block instead.
    assert to_detection({"label": "pink block", "x": 1.0, "y": 0.0}).name == "pink_block"
    assert _targets("Pick up the pink block.") == ["pink_block"]
    assert _targets("Put the pink ball in the box.") == ["pink_ball", "pink_ball", "box"]
