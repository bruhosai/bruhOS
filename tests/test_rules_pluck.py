"""Pluck instruction must not plan the rest and report success.

No whitelist skill can pluck, so planning the rest of the instruction
would seal a successful episode for plucking that never happened. The
planner must return no plan instead, while negated ("do not pluck",
"without plucking") and noun/adjective uses -- including modified ones
("the red pluck bin", "the freshly plucked red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pluck the string and wave hello.', 'Plucking the string, grab the red block.', 'Grab the red block, then pluck the string.', 'He plucks the string, wave hello.', 'Never wave, pluck the string and grab the red block.', 'Pluck the string, then stand up.'])
def test_pluck_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pluck the string, wave hello.', ['wave()']), ('Without plucking the string, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pluck the string, wave hello.', ['wave()']), ('Do not ever pluck the string, wave hello.', ['wave()']), ('Cannot pluck the string, wave hello.', ['wave()']), ("Shouldn't pluck the string, wave hello.", ['wave()']), ('Do not quickly pluck the string, wave hello.', ['wave()']), ('Grab the red block near the pluck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pluck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly plucked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was plucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly plucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new pluck bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pluck():
    assert _plan('Stop plucking the string.') == ['stop()']
