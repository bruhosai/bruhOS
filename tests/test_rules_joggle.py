"""Joggle instruction must not plan the rest and report success.

No whitelist skill can joggle, so planning the rest of the instruction
would seal a successful episode for joggling that never happened. The
planner must return no plan instead, while negated ("do not joggle",
"without joggling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Joggle the sheet and wave hello.', 'Joggling the sheet, grab the red block.', 'Grab the red block, then joggle the sheet.', 'He joggles the sheet, wave hello.', 'Never wave, joggle the sheet and grab the red block.', 'Joggle the sheet, then stand up.', 'After you joggled the sheet, wave hello.'])
def test_joggle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not joggle the sheet, wave hello.', ['wave()']), ('Without joggling the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never joggle the sheet, wave hello.', ['wave()']), ('Do not ever joggle the sheet, wave hello.', ['wave()']), ('Cannot joggle the sheet, wave hello.', ['wave()']), ("Shouldn't joggle the sheet, wave hello.", ['wave()']), ('Do not quickly joggle the sheet, wave hello.', ['wave()']), ('Grab the joggled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the joggled sheet.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_joggle():
    assert _plan("Stop joggling the sheet.") == ["stop()"]
