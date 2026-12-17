"""Suture instruction must not plan the rest and report success.

No whitelist skill can suture, so planning the rest of the instruction
would seal a successful episode for suturing that never happened. The
planner must return no plan instead, while negated ("do not suture",
"without suturing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Suture the wound and wave hello.', 'Suturing the wound, grab the red block.', 'Grab the red block, then suture the wound.', 'He sutures the wound, wave hello.', 'Never wave, suture the wound and grab the red block.', 'Suture the wound, then stand up.', 'After you sutured the wound, wave hello.'])
def test_suture_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not suture the wound, wave hello.', ['wave()']), ('Without suturing the wound, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never suture the wound, wave hello.', ['wave()']), ('Do not ever suture the wound, wave hello.', ['wave()']), ('Cannot suture the wound, wave hello.', ['wave()']), ("Shouldn't suture the wound, wave hello.", ['wave()']), ('Do not quickly suture the wound, wave hello.', ['wave()']), ('Grab the sutured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the suture.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_suture():
    assert _plan("Stop suturing the wound.") == ["stop()"]
