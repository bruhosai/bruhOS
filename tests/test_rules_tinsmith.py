"""Tinsmith instruction must not plan the rest and report success.

No whitelist skill can tinsmith, so planning the rest of the instruction
would seal a successful episode for tinsmithing that never happened. The
planner must return no plan instead, while negated ("do not tinsmith",
"without tinsmithing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tinsmith the pan and wave hello.', 'Tinsmithing the pan, grab the red block.', 'Grab the red block, then tinsmith the pan.', 'He tinsmiths the pan, wave hello.', 'Never wave, tinsmith the pan and grab the red block.', 'Tinsmith the pan, then stand up.', 'After you tinsmithed the pan, wave hello.'])
def test_tinsmith_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tinsmith the pan, wave hello.', ['wave()']), ('Without tinsmithing the pan, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tinsmith the pan, wave hello.', ['wave()']), ('Do not ever tinsmith the pan, wave hello.', ['wave()']), ('Cannot tinsmith the pan, wave hello.', ['wave()']), ("Shouldn't tinsmith the pan, wave hello.", ['wave()']), ('Do not quickly tinsmith the pan, wave hello.', ['wave()']), ('Grab the tinsmithed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tinsmithed pan.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tinsmith():
    assert _plan("Stop tinsmithing the pan.") == ["stop()"]
