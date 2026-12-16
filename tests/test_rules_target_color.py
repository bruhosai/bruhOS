"""A color word must describe the noun it precedes, not the first noun found.

On base, ``_target`` took the first color anywhere in the instruction and
paired it with the first noun, so "Pick up the ball next to the red block"
planned ``walk_toward(red_ball)`` -- an object that does not exist in the
scene -- instead of targeting the ball.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _targets(instruction):
    plan = RulesPlanner().plan(instruction, Observation(t=0, frame=0), [])
    return [c.args["target"] for c in plan if "target" in c.args]


def test_color_of_a_later_object_is_not_paired_with_the_first_noun():
    assert _targets("Pick up the ball next to the red block.") == ["ball"]
    assert _targets("Walk to the block near the yellow ball.") == ["block"]
    assert _targets("Kick the ball toward the red box.")[0] == "ball"


def test_adjacent_color_still_describes_its_noun():
    assert _targets("Pick up the red ball next to the blue block.") == ["red_ball"]
    assert _targets("Pick up the red block.") == ["red_block"]


def test_color_without_a_noun_is_unchanged():
    assert _targets("Grab the blue one.") == ["blue"]
    assert _targets("Put the red one in the box.") == ["red", "red", "box"]
