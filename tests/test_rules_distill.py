"""Distill instruction must not plan the rest and report success.

No whitelist skill can distill, so planning the rest of the instruction
would seal a successful episode for distilling that never happened. The
planner must return no plan instead, while negated ("do not distill",
"without distilling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Distill the water and wave hello.', 'Distilling the water, grab the red block.', 'Grab the red block, then distill the water.', 'He distills the water, wave hello.', 'Never wave, distill the water and grab the red block.', 'Distill the water, then stand up.', 'Distiling the water, wave hello.', 'After you distiled the water, wave hello.'])
def test_distill_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not distill the water, wave hello.', ['wave()']), ('Without distilling the water, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never distill the water, wave hello.', ['wave()']), ('Do not ever distill the water, wave hello.', ['wave()']), ('Cannot distill the water, wave hello.', ['wave()']), ("Shouldn't distill the water, wave hello.", ['wave()']), ('Do not quickly distill the water, wave hello.', ['wave()']), ('Grab the red block near the distill bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_distill():
    assert _plan('Stop distilling the water.') == ["stop()"]
