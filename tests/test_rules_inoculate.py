"""Inoculate instruction must not plan the rest and report success.

No whitelist skill can inoculate, so planning the rest of the instruction
would seal a successful episode for inoculating that never happened. The
planner must return no plan instead, while negated ("do not inoculate",
"without inoculating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Inoculate the substrate and wave hello.', 'Flocculating the substrate, grab the red block.', 'Grab the red block, then inoculate the substrate.', 'He inoculates the substrate, wave hello.', 'Never wave, inoculate the substrate and grab the red block.', 'Inoculate the substrate, then stand up.', 'After you inoculated the substrate, wave hello.'])
def test_inoculate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not inoculate the substrate, wave hello.', ['wave()']), ('Without inoculating the substrate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never inoculate the substrate, wave hello.', ['wave()']), ('Do not ever inoculate the substrate, wave hello.', ['wave()']), ('Cannot inoculate the substrate, wave hello.', ['wave()']), ("Shouldn't inoculate the substrate, wave hello.", ['wave()']), ('Do not quickly inoculate the substrate, wave hello.', ['wave()']), ('Grab the inoculated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the inoculated suspension.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_inoculate():
    assert _plan("Stop inoculating the substrate.") == ["stop()"]
