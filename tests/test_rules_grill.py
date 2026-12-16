"""Grill instruction must not plan the rest and report success.

No whitelist skill can grill, so planning the rest of the instruction
would seal a successful episode for grilling that never happened. The
planner must return no plan instead, while negated ("do not grill",
"without grilling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Grill the corn and wave hello.', 'Grilling the corn, grab the red block.', 'Grab the red block, then grill the corn.', 'He grills the corn, wave hello.', 'Never wave, grill the corn and grab the red block.', 'Grill the corn, then stand up.'])
def test_grill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grill the corn, wave hello.', ['wave()']), ('Without grilling the corn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never grill the corn, wave hello.', ['wave()']), ('Do not ever grill the corn, wave hello.', ['wave()']), ('Cannot grill the corn, wave hello.', ['wave()']), ("Shouldn't grill the corn, wave hello.", ['wave()']), ('Do not quickly grill the corn, wave hello.', ['wave()']), ('Grab the grill red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the charcoal grill red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_grill():
    assert _plan('Stop grilling the corn.') == ["stop()"]
