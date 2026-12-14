"""run_eval must not mutate the caller's prompt world overrides."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval
from bruhos.sim.kinematic import WorldObject


def test_reused_prompt_list_gets_the_same_scene_twice():
    red = WorldObject("block", "red", 0.6, 0.25)
    events = []
    prompts = [{
        "text": "Put the red block in the box.",
        "expect": ["event:in_box:red_block"],
        "world": {"objects": [red, WorldObject("box", None, 0.9, 0.0)], "events": events},
    }]

    first = run_eval(RulesPlanner, prompts=prompts)
    second = run_eval(RulesPlanner, prompts=prompts)

    assert first.results[0].passed, first.results[0]
    assert second.results[0].passed, second.results[0]
    # The caller's scene description is untouched by either run.
    assert red.in_box is False
    assert (red.x, red.y) == (0.6, 0.25)
    assert events == []
