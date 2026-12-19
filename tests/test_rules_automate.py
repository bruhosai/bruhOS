"""Automate instruction must not plan the rest and report success.

No whitelist skill can automate, so planning the rest of the instruction
would seal a successful episode for automating that never happened. The
planner must return no plan instead, while negated ("do not automate",
"without automating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Automate the process and wave hello.', 'Automating the process, grab the red block.', 'Grab the red block, then automate the process.', 'He automates the process, wave hello.', 'Never wave, automate the process and grab the red block.', 'Automate the process, then stand up.', 'After you automated the process, wave hello.'])
def test_automate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not automate the process, wave hello.', ['wave()']), ('Without automating the process, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never automate the process, wave hello.', ['wave()']), ('Do not ever automate the process, wave hello.', ['wave()']), ('Cannot automate the process, wave hello.', ['wave()']), ("Shouldn't automate the process, wave hello.", ['wave()']), ('Do not quickly automate the process, wave hello.', ['wave()']), ('Grab the automated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the automate.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_automate():
    assert _plan("Stop automating the process.") == ["stop()"]
