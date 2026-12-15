"""Splice instruction must not plan the rest and report success.

No whitelist skill can splice, so planning the rest of the instruction
would seal a successful episode for splicing that never happened. The
planner must return no plan instead, while negated ("do not splice",
"without splicing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Splice the cable and wave hello.', 'Splicing the cable, grab the red block.', 'Grab the red block, then splice the cable.', 'He splices the cable, wave hello.', 'Never wave, splice the cable and grab the red block.', 'Splice the cable, then stand up.', 'After you spliced the cable, wave hello.'])
def test_splice_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not splice the cable, wave hello.', ['wave()']), ('Without splicing the cable, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never splice the cable, wave hello.', ['wave()']), ('Do not ever splice the cable, wave hello.', ['wave()']), ('Cannot splice the cable, wave hello.', ['wave()']), ("Shouldn't splice the cable, wave hello.", ['wave()']), ('Do not quickly splice the cable, wave hello.', ['wave()']), ('Grab the spliced red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the spliced cable.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_splice():
    assert _plan("Stop splicing the cable.") == ["stop()"]
