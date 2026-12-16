"""Ream instruction must not plan the rest and report success.

No whitelist skill can ream, so planning the rest of the instruction
would seal a successful episode for reaming that never happened. The
planner must return no plan instead, while negated ("do not ream",
"without reaming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ream the bore and wave hello.', 'Reaming the bore, grab the red block.', 'Grab the red block, then ream the bore.', 'He reams the bore, wave hello.', 'Never wave, ream the bore and grab the red block.', 'Ream the bore, then stand up.', 'After you reamed the bore, wave hello.'])
def test_ream_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ream the bore, wave hello.', ['wave()']), ('Without reaming the bore, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ream the bore, wave hello.', ['wave()']), ('Do not ever ream the bore, wave hello.', ['wave()']), ('Cannot ream the bore, wave hello.', ['wave()']), ("Shouldn't ream the bore, wave hello.", ['wave()']), ('Do not quickly ream the bore, wave hello.', ['wave()']), ('Grab the reamed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the ream.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ream():
    assert _plan("Stop reaming the bore.") == ["stop()"]
