"""Clinch instruction must not plan the rest and report success.

No whitelist skill can clinch, so planning the rest of the instruction
would seal a successful episode for clinching that never happened. The
planner must return no plan instead, while negated ("do not clinch",
"without clinching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Clinch the nail and wave hello.', 'Clinching the nail, grab the red block.', 'Grab the red block, then clinch the nail.', 'He clinches the nail, wave hello.', 'Never wave, clinch the nail and grab the red block.', 'Clinch the nail, then stand up.', 'After you clinched the nail, wave hello.'])
def test_clinch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not clinch the nail, wave hello.', ['wave()']), ('Without clinching the nail, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never clinch the nail, wave hello.', ['wave()']), ('Do not ever clinch the nail, wave hello.', ['wave()']), ('Cannot clinch the nail, wave hello.', ['wave()']), ("Shouldn't clinch the nail, wave hello.", ['wave()']), ('Do not quickly clinch the nail, wave hello.', ['wave()']), ('Grab the clinched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the clinched nail.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_clinch():
    assert _plan("Stop clinching the nail.") == ["stop()"]
