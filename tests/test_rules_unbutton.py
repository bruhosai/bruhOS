"""Unbutton instruction must not plan the rest and report success.

No whitelist skill can unbutton, so planning the rest of the instruction
would seal a successful episode for unbuttoning that never happened. The
planner must return no plan instead, while negated ("do not unbutton",
"without unbuttoning", coordinated "do not grab or unbutton"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
unbutton bin", "my red unbutton bin", "the freshly unbuttoned red block") --
and passive descriptions ("the red block that was unbuttoned", "was freshly
unbuttoned") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unbutton the shirt and wave hello.', 'Unbuttoning the shirt, grab the red block.', 'Grab the red block, then unbutton the shirt.', 'He unbuttons the shirt, wave hello.', 'Never wave, unbutton the shirt and grab the red block.', 'Unbutton the shirt, then stand up.'])
def test_unbutton_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unbutton the shirt, wave hello.', ['wave()']), ('Without unbuttoning the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unbutton the shirt, wave hello.', ['wave()']), ('Do not ever unbutton the shirt, wave hello.', ['wave()']), ('Cannot unbutton the shirt, wave hello.', ['wave()']), ("Shouldn't unbutton the shirt, wave hello.", ['wave()']), ('Do not quickly unbutton the shirt, wave hello.', ['wave()']), ('Grab the red block near the unbutton bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red unbutton bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly unbuttoned red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new unbutton bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red unbutton bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was unbuttoned.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly unbuttoned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or unbutton the shirt, stand up.', ['stand_up()']), ('Grab the red block that gets unbuttoned.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or unbutton the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unbutton():
    assert _plan('Stop unbuttoning the shirt.') == ['stop()']
