"""Weave instruction must not plan the rest and report success.

No whitelist skill can weave, so planning the rest of the instruction
would seal a successful episode for weaving that never happened. The
planner must return no plan instead, while negated ("do not weave",
"without weaving") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Weave the cloth and wave hello.', 'Weaving the cloth, grab the red block.', 'Grab the red block, then weave the cloth.', 'He weaves the cloth, wave hello.', 'Never wave, weave the cloth and grab the red block.', 'Weave the cloth, then stand up.'])
def test_weave_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not weave the cloth, wave hello.', ['wave()']), ('Without weaving the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never weave the cloth, wave hello.', ['wave()']), ('Do not ever weave the cloth, wave hello.', ['wave()']), ('Cannot weave the cloth, wave hello.', ['wave()']), ("Shouldn't weave the cloth, wave hello.", ['wave()']), ('Do not quickly weave the cloth, wave hello.', ['wave()']), ('Grab the weave red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the hand woven red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_weave():
    assert _plan('Stop weaving the cloth.') == ["stop()"]
