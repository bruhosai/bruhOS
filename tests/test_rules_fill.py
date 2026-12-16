"""A fill instruction must not plan the rest and report success.

No whitelist skill can fill, so planning the rest of the instruction
would seal a successful episode for filling that never happened. The
planner must return no plan instead, while negated ("do not fill",
"without filling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fill the cup and wave hello.', 'Filling the cup, grab the red block.', 'Grab the red block, then fill the cup.', 'He fills the cup, wave hello.', 'Never wave, fill the cup and grab the red block.', 'Fill the cup, then stand up.'])
def test_fill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fill the cup, wave hello.', ['wave()']), ('Without filling the cup, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fill the cup, wave hello.', ['wave()']), ('Do not ever fill the cup, wave hello.', ['wave()']), ('Cannot fill the cup, wave hello.', ['wave()']), ("Shouldn't fill the cup, wave hello.", ['wave()']), ('Do not quickly fill the cup, wave hello.', ['wave()']), ('Grab the pie filling and wave hello.', ['wave()']), ('Do not jump or fill the cup, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fill():
    assert _plan('Stop filling the cup.') == ["stop()"]
