"""Bore instruction must not plan the rest and report success.

No whitelist skill can bore, so planning the rest of the instruction
would seal a successful episode for boring that never happened. The
planner must return no plan instead, while negated ("do not bore",
"without boring") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bore the panel and wave hello.', 'Boreping the panel, grab the red block.', 'Grab the red block, then bore the panel.', 'He bores the panel, wave hello.', 'Never wave, bore the panel and grab the red block.', 'Bore the panel, then stand up.', 'After you bored the panel, wave hello.'])
def test_bore_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bore the panel, wave hello.', ['wave()']), ('Without boring the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bore the panel, wave hello.', ['wave()']), ('Do not ever bore the panel, wave hello.', ['wave()']), ('Cannot bore the panel, wave hello.', ['wave()']), ("Shouldn't bore the panel, wave hello.", ['wave()']), ('Do not quickly bore the panel, wave hello.', ['wave()']), ('Grab the bored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bore.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bore():
    assert _plan("Stop boring the panel.") == ["stop()"]
