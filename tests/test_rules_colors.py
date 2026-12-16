"""The rules planner must not drop a named basic colour and grab any block instead.

On base, COLORS lacked pink/brown/gray, so "pick up the pink block" planned
walk_toward(target="block") and the episode reported success holding the
red block. Preserving the colour makes the target pink_block: a body that
can see a pink block matches it, and one that cannot fails honestly instead
of certifying the wrong object.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim import SimBody


def _plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("word,target", [
    ("pink", "pink_block"), ("brown", "brown_block"),
    ("gray", "gray_block"), ("grey", "gray_block"),
])
def test_named_colour_is_kept_in_the_pickup_target(word, target):
    assert _plan(f"Pick up the {word} block.") == [
        ("walk_toward", {"target": target}), ("grab", {})]


def test_named_colour_is_kept_in_the_delivery_target():
    plan = _plan("Put the pink block in the box.")
    assert plan[0] == ("detect", {"target": "pink_block"})
    assert plan[1] == ("walk_toward", {"target": "pink_block"})


def test_pink_pickup_no_longer_grabs_the_red_block():
    body = SimBody()  # tabletop scene has no pink block
    ep = Runtime(body, RulesPlanner()).run("Pick up the pink block.")
    assert not ep.success
    assert body.world.holding is None
    assert not any(e.startswith("grab:") for e in body.world.events)


def test_existing_colours_still_plan():
    assert _plan("Pick up the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
