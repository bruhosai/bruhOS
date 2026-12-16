"""Chomp instruction must not plan the rest and report success.

No whitelist skill can chomp, so planning the rest of the instruction
would seal a successful episode for chomping that never happened. The
planner must return no plan instead, while negated ("do not chomp",
"without chomping") and noun/adjective uses -- including modified ones
("the red chomp bin", "the freshly chomped red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chomp the carrot and wave hello.', 'Chomping the carrot, grab the red block.', 'Grab the red block, then chomp the carrot.', 'He chomps the carrot, wave hello.', 'Never wave, chomp the carrot and grab the red block.', 'Chomp the carrot, then stand up.'])
def test_chomp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chomp the carrot, wave hello.', ['wave()']), ('Without chomping the carrot, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chomp the carrot, wave hello.', ['wave()']), ('Do not ever chomp the carrot, wave hello.', ['wave()']), ('Cannot chomp the carrot, wave hello.', ['wave()']), ("Shouldn't chomp the carrot, wave hello.", ['wave()']), ('Do not quickly chomp the carrot, wave hello.', ['wave()']), ('Grab the red block near the chomp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chomp bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chomped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chomped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chomped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new chomp bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chomp():
    assert _plan('Stop chomping the carrot.') == ['stop()']
