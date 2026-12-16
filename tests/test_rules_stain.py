"""Stain instruction must not plan the rest and report success.

No whitelist skill can stain, so planning the rest of the instruction
would seal a successful episode for staining that never happened. The
planner must return no plan instead, while negated ("do not stain",
"without staining", coordinated "do not grab or stain"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
stain bin", "my red stain bin", "the freshly stained red block") --
and passive descriptions ("the red block that was stained", "was freshly
stained") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stain the shirt and wave hello.', 'Staining the shirt, grab the red block.', 'Grab the red block, then stain the shirt.', 'He stains the shirt, wave hello.', 'Never wave, stain the shirt and grab the red block.', 'Stain the shirt, then stand up.'])
def test_stain_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stain the shirt, wave hello.', ['wave()']), ('Without staining the shirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stain the shirt, wave hello.', ['wave()']), ('Do not ever stain the shirt, wave hello.', ['wave()']), ('Cannot stain the shirt, wave hello.', ['wave()']), ("Shouldn't stain the shirt, wave hello.", ['wave()']), ('Do not quickly stain the shirt, wave hello.', ['wave()']), ('Grab the red block near the stain bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stain bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stained red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new stain bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stain bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stained.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stained.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stain the shirt, stand up.', ['stand_up()']), ('Grab the red block that gets stained.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or stain the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stain():
    assert _plan('Stop staining the shirt.') == ['stop()']
