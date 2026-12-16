"""Trim instruction must not plan the rest and report success.

No whitelist skill can trim, so planning the rest of the instruction
would seal a successful episode for trimming that never happened. The
planner must return no plan instead, while negated ("do not trim",
"without trimming") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Trim the hedge and wave hello.', 'Trimming the hedge, grab the red block.', 'Grab the red block, then trim the hedge.', 'He trims the hedge, wave hello.', 'Never wave, trim the hedge and grab the red block.', 'Trim the hedge, then stand up.'])
def test_trim_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not trim the hedge, wave hello.', ['wave()']), ('Without trimming the hedge, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never trim the hedge, wave hello.', ['wave()']), ('Do not ever trim the hedge, wave hello.', ['wave()']), ('Cannot trim the hedge, wave hello.', ['wave()']), ("Shouldn't trim the hedge, wave hello.", ['wave()']), ('Do not quickly trim the hedge, wave hello.', ['wave()']), ('Grab the trim red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the lace trim red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_trim():
    assert _plan('Stop trimming the hedge.') == ["stop()"]
