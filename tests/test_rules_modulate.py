"""Modulate instruction must not plan the rest and report success.

No whitelist skill can modulate, so planning the rest of the instruction
would seal a successful episode for modulating that never happened. The
planner must return no plan instead, while negated ("do not modulate",
"without modulating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Modulate the signal and wave hello.', 'Modulating the signal, grab the red block.', 'Grab the red block, then modulate the signal.', 'He modulates the signal, wave hello.', 'Never wave, modulate the signal and grab the red block.', 'Modulate the signal, then stand up.', 'After you modulated the signal, wave hello.'])
def test_modulate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not modulate the signal, wave hello.', ['wave()']), ('Without modulating the signal, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never modulate the signal, wave hello.', ['wave()']), ('Do not ever modulate the signal, wave hello.', ['wave()']), ('Cannot modulate the signal, wave hello.', ['wave()']), ("Shouldn't modulate the signal, wave hello.", ['wave()']), ('Do not quickly modulate the signal, wave hello.', ['wave()']), ('Grab the modulated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the modulate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_modulate():
    assert _plan("Stop modulating the signal.") == ["stop()"]
