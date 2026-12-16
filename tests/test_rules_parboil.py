"""Parboil instruction must not plan the rest and report success.

No whitelist skill can parboil, so planning the rest of the instruction
would seal a successful episode for parboiling that never happened. The
planner must return no plan instead, while negated ("do not parboil",
"without parboiling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Parboil the potatoes and wave hello.', 'Parboiling the potatoes, grab the red block.', 'Grab the red block, then parboil the potatoes.', 'He parboils the potatoes, wave hello.', 'Never wave, parboil the potatoes and grab the red block.', 'Parboil the potatoes, then stand up.'])
def test_parboil_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not parboil the potatoes, wave hello.', ['wave()']), ('Without parboiling the potatoes, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never parboil the potatoes, wave hello.', ['wave()']), ('Do not ever parboil the potatoes, wave hello.', ['wave()']), ('Cannot parboil the potatoes, wave hello.', ['wave()']), ("Shouldn't parboil the potatoes, wave hello.", ['wave()']), ('Do not quickly parboil the potatoes, wave hello.', ['wave()']), ('Grab the red block near the parboil bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly parboiled red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_parboil():
    assert _plan('Stop parboiling the potatoes.') == ["stop()"]
