"""A tickle instruction must not plan the rest and report success.

No whitelist skill can tickle, so planning the rest of the instruction
would seal a successful episode for tickling that never happened. The
planner must return no plan instead, while negated ("do not tickle",
"without tickling") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tickle me and wave hello.', 'Tickling me, grab the red block.', 'Put the red block in the box, then tickle me.', 'He tickles me, wave hello.', 'Never wave, tickle me and grab the red block.', 'Tickle me, then stand up.'])
def test_tickle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not tickle me, wave hello.", ["wave()"]),
    ("Without tickling me, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never tickle me, wave hello.", ["wave()"]),
    ("Do not ever tickle me, wave hello.", ["wave()"]),
    ("Cannot tickle me, wave hello.", ["wave()"]),
    ("Wave at the tickle monster.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tickle():
    assert _plan("Stop tickling me.") == ["stop()"]
