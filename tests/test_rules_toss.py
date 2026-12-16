"""Toss instruction must not plan the rest and report success.

No whitelist skill can toss, so planning the rest of the instruction
would seal a successful episode for tossing that never happened. The
planner must return no plan instead, while negated ("do not toss",
"without tossing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Toss the salad and wave hello.', 'Tossing the salad, grab the red block.', 'Grab the red block, then toss the salad.', 'He tosses the salad, wave hello.', 'Never wave, toss the salad and grab the red block.', 'Toss the salad, then stand up.'])
def test_toss_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not toss the salad, wave hello.', ['wave()']), ('Without tossing the salad, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never toss the salad, wave hello.', ['wave()']), ('Do not ever toss the salad, wave hello.', ['wave()']), ('Cannot toss the salad, wave hello.', ['wave()']), ("Shouldn't toss the salad, wave hello.", ['wave()']), ('Do not quickly toss the salad, wave hello.', ['wave()']), ('Grab the red block near the toss.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block after the coin toss, wave hello.', ['wave()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_toss():
    assert _plan('Stop tossing the salad.') == ["stop()"]
