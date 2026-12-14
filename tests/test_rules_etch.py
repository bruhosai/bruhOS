"""Etch instruction must not plan the rest and report success.

No whitelist skill can etch, so planning the rest of the instruction
would seal a successful episode for etching that never happened. The
planner must return no plan instead, while negated ("do not etch",
"without etching") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Etch the glass and wave hello.', 'Etching the glass, grab the red block.', 'Grab the red block, then etch the glass.', 'He etches the glass, wave hello.', 'Never wave, etch the glass and grab the red block.', 'Etch the glass, then stand up.', 'After you etched the glass, wave hello.'])
def test_etch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not etch the glass, wave hello.', ['wave()']), ('Without etching the glass, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never etch the glass, wave hello.', ['wave()']), ('Do not ever etch the glass, wave hello.', ['wave()']), ('Cannot etch the glass, wave hello.', ['wave()']), ("Shouldn't etch the glass, wave hello.", ['wave()']), ('Do not quickly etch the glass, wave hello.', ['wave()']), ('Grab the etched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the etch.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_etch():
    assert _plan("Stop etching the glass.") == ["stop()"]
