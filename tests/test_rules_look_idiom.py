""""Take a look at X" is a look instruction, not a grab.

Failing-test-first for a reproduced defect: on base, the pick-up branch
matched the verb "take" before the look branch ever ran, so
"Take a look at the red block." planned walk_toward + grab — the robot
physically picked up an object it was only asked to look at.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


def test_take_a_look_at_object_looks_instead_of_grabbing():
    assert _plan("Take a look at the red block.") == ["look_at(target=red_block)"]


def test_take_a_peek_at_object_looks_instead_of_grabbing():
    assert _plan("Take a peek at the box.") == ["look_at(target=box)"]


def test_take_object_still_grabs():
    assert _plan("Take the red block.") == ["walk_toward(target=red_block)", "grab()"]


def test_look_at_object_unchanged():
    assert _plan("Look at the red block.") == ["look_at(target=red_block)"]
