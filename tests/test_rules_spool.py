"""Spool instruction must not plan the rest and report success.

No whitelist skill can spool, so planning the rest of the instruction
would seal a successful episode for spooling that never happened. The
planner must return no plan instead, while negated ("do not spool",
"without spooling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Spool the yarn and wave hello.', 'Spooling the yarn, grab the red block.', 'Grab the red block, then spool the yarn.', 'He spools the yarn, wave hello.', 'Never wave, spool the yarn and grab the red block.', 'Spool the yarn, then stand up.', 'After you spooled the yarn, wave hello.'])
def test_spool_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not spool the yarn, wave hello.', ['wave()']), ('Without spooling the yarn, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never spool the yarn, wave hello.', ['wave()']), ('Do not ever spool the yarn, wave hello.', ['wave()']), ('Cannot spool the yarn, wave hello.', ['wave()']), ("Shouldn't spool the yarn, wave hello.", ['wave()']), ('Do not quickly spool the yarn, wave hello.', ['wave()']), ('Grab the spooled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the spooled yarn.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_spool():
    assert _plan("Stop spooling the yarn.") == ["stop()"]
