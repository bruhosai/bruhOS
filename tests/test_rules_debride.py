"""Debride instruction must not plan the rest and report success.

No whitelist skill can debride, so planning the rest of the instruction
would seal a successful episode for debriding that never happened. The
planner must return no plan instead, while negated ("do not debride",
"without debriding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Debride the wound and wave hello.', 'Debrideing the wound, grab the red block.', 'Grab the red block, then debride the wound.', 'He debrides the wound, wave hello.', 'Never wave, debride the wound and grab the red block.', 'Debride the wound, then stand up.', 'After you debrided the wound, wave hello.'])
def test_debride_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not debride the wound, wave hello.', ['wave()']), ('Without debriding the wound, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never debride the wound, wave hello.', ['wave()']), ('Do not ever debride the wound, wave hello.', ['wave()']), ('Cannot debride the wound, wave hello.', ['wave()']), ("Shouldn't debride the wound, wave hello.", ['wave()']), ('Do not quickly debride the wound, wave hello.', ['wave()']), ('Grab the debrided red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the debride.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_debride():
    assert _plan("Stop debriding the wound.") == ["stop()"]
