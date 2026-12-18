"""Centralize instruction must not plan the rest and report success.

No whitelist skill can centralize, so planning the rest of the instruction
would seal a successful episode for centralizing that never happened. The
planner must return no plan instead, while negated ("do not centralize",
"without centralizing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Centralize the system and wave hello.', 'Centralizing the system, grab the red block.', 'Grab the red block, then centralize the system.', 'He centralizes the system, wave hello.', 'Never wave, centralize the system and grab the red block.', 'Centralize the system, then stand up.', 'After you centralized the system, wave hello.'])
def test_centralize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not centralize the system, wave hello.', ['wave()']), ('Without centralizing the system, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never centralize the system, wave hello.', ['wave()']), ('Do not ever centralize the system, wave hello.', ['wave()']), ('Cannot centralize the system, wave hello.', ['wave()']), ("Shouldn't centralize the system, wave hello.", ['wave()']), ('Do not quickly centralize the system, wave hello.', ['wave()']), ('Grab the centralized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the centralize.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_centralize():
    assert _plan("Stop centralizing the system.") == ["stop()"]
