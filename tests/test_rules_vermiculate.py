"""Vermiculate instruction must not plan the rest and report success.

No whitelist skill can vermiculate, so planning the rest of the instruction
would seal a successful episode for vermiculating that never happened. The
planner must return no plan instead, while negated ("do not vermiculate",
"without vermiculating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vermiculate the panel and wave hello.', 'Vermiculating the panel, grab the red block.', 'Grab the red block, then vermiculate the panel.', 'He vermiculates the panel, wave hello.', 'Never wave, vermiculate the panel and grab the red block.', 'Vermiculate the panel, then stand up.', 'After you vermiculated the panel, wave hello.'])
def test_vermiculate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vermiculate the panel, wave hello.', ['wave()']), ('Without vermiculating the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vermiculate the panel, wave hello.', ['wave()']), ('Do not ever vermiculate the panel, wave hello.', ['wave()']), ('Cannot vermiculate the panel, wave hello.', ['wave()']), ("Shouldn't vermiculate the panel, wave hello.", ['wave()']), ('Do not quickly vermiculate the panel, wave hello.', ['wave()']), ('Grab the vermiculated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the vermiculated panel.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vermiculate():
    assert _plan("Stop vermiculating the panel.") == ["stop()"]
