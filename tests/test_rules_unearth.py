"""Unearth instruction must not plan the rest and report success.

No whitelist skill can unearth, so planning the rest of the instruction
would seal a successful episode for unearthing that never happened. The
planner must return no plan instead, while negated ("do not unearth",
"without unearthing", coordinated "do not grab or unearth"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
unearth bin", "my red unearth bin", "the freshly unearthed red block") --
and passive descriptions ("the red block that was unearthed", "was freshly
unearthed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unearth the treasure and wave hello.', 'Unearthing the treasure, grab the red block.', 'Grab the red block, then unearth the treasure.', 'He unearths the treasure, wave hello.', 'Never wave, unearth the treasure and grab the red block.', 'Unearth the treasure, then stand up.'])
def test_unearth_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unearth the treasure, wave hello.', ['wave()']), ('Without unearthing the treasure, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unearth the treasure, wave hello.', ['wave()']), ('Do not ever unearth the treasure, wave hello.', ['wave()']), ('Cannot unearth the treasure, wave hello.', ['wave()']), ("Shouldn't unearth the treasure, wave hello.", ['wave()']), ('Do not quickly unearth the treasure, wave hello.', ['wave()']), ('Grab the red block near the unearth bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red unearth bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly unearthed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new unearth bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red unearth bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was unearthed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly unearthed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or unearth the treasure, stand up.', ['stand_up()']), ('Grab the red block that gets unearthed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or unearth the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unearth():
    assert _plan('Stop unearthing the treasure.') == ['stop()']
