"""Embroider instruction must not plan the rest and report success.

No whitelist skill can embroider, so planning the rest of the instruction
would seal a successful episode for embroidering that never happened. The
planner must return no plan instead, while negated ("do not embroider",
"without embroidering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Embroider the cloth and wave hello.', 'Embroidering the cloth, grab the red block.', 'Grab the red block, then embroider the cloth.', 'He embroiders the cloth, wave hello.', 'Never wave, embroider the cloth and grab the red block.', 'Embroider the cloth, then stand up.'])
def test_embroider_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not embroider the cloth, wave hello.', ['wave()']), ('Without embroidering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never embroider the cloth, wave hello.', ['wave()']), ('Do not ever embroider the cloth, wave hello.', ['wave()']), ('Cannot embroider the cloth, wave hello.', ['wave()']), ("Shouldn't embroider the cloth, wave hello.", ['wave()']), ('Do not quickly embroider the cloth, wave hello.', ['wave()']), ('Grab the hand embroidered red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_embroider():
    assert _plan('Stop embroidering the cloth.') == ["stop()"]
