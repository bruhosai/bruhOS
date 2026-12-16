"""Shovel instruction must not plan the rest and report success.

No whitelist skill can shovel, so planning the rest of the instruction
would seal a successful episode for shoveling that never happened. The
planner must return no plan instead, while negated ("do not shovel",
"without shoveling", coordinated "do not grab or shovel"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
shovel bin", "my red shovel bin", "the freshly shoveled red block") --
and passive descriptions ("the red block that was shoveled", "was freshly
shoveled") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shovel the snow and wave hello.', 'Shoveling the snow, grab the red block.', 'Grab the red block, then shovel the snow.', 'He shovels the snow, wave hello.', 'Never wave, shovel the snow and grab the red block.', 'Shovel the snow, then stand up.', 'Shovelled the snow and wave hello.'])(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shovel the snow, wave hello.', ['wave()']), ('Without shoveling the snow, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shovel the snow, wave hello.', ['wave()']), ('Do not ever shovel the snow, wave hello.', ['wave()']), ('Cannot shovel the snow, wave hello.', ['wave()']), ("Shouldn't shovel the snow, wave hello.", ['wave()']), ('Do not quickly shovel the snow, wave hello.', ['wave()']), ('Grab the red block near the shovel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shovel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shoveled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new shovel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shovel bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shoveled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shoveled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shovel the snow, stand up.', ['stand_up()']), ('Grab the red block that gets shoveled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or shovel the thing, stand up.', ['stand_up()']), ('Grab the red block that gets shovelled.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shovel():
    assert _plan('Stop shoveling the snow.') == ['stop()']
