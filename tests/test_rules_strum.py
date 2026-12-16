"""Strum instruction must not plan the rest and report success.

No whitelist skill can strum, so planning the rest of the instruction
would seal a successful episode for strumming that never happened. The
planner must return no plan instead, while negated ("do not strum",
"without strumming") and noun/adjective uses -- including modified ones
("the red strum bin", "the freshly strummed red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Strum the guitar and wave hello.', 'Strumming the guitar, grab the red block.', 'Grab the red block, then strum the guitar.', 'He strums the guitar, wave hello.', 'Never wave, strum the guitar and grab the red block.', 'Strum the guitar, then stand up.'])
def test_strum_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not strum the guitar, wave hello.', ['wave()']), ('Without strumming the guitar, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never strum the guitar, wave hello.', ['wave()']), ('Do not ever strum the guitar, wave hello.', ['wave()']), ('Cannot strum the guitar, wave hello.', ['wave()']), ("Shouldn't strum the guitar, wave hello.", ['wave()']), ('Do not quickly strum the guitar, wave hello.', ['wave()']), ('Grab the red block near the strum bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red strum bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly strummed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was strummed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly strummed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new strum bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_strum():
    assert _plan('Stop strumming the guitar.') == ['stop()']
