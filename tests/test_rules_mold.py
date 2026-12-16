"""Mold instruction must not plan the rest and report success.

No whitelist skill can mold, so planning the rest of the instruction
would seal a successful episode for molding that never happened. The
planner must return no plan instead, while negated ("do not mold",
"without molding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mold the clay and wave hello.', 'Molding the clay, grab the red block.', 'Grab the red block, then mold the clay.', 'He molds the clay, wave hello.', 'Never wave, mold the clay and grab the red block.', 'Mold the clay, then stand up.'])
def test_mold_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mold the clay, wave hello.', ['wave()']), ('Without molding the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mold the clay, wave hello.', ['wave()']), ('Do not ever mold the clay, wave hello.', ['wave()']), ('Cannot mold the clay, wave hello.', ['wave()']), ("Shouldn't mold the clay, wave hello.", ['wave()']), ('Do not quickly mold the clay, wave hello.', ['wave()']), ('Grab the red block near the mold.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the molding red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mold():
    assert _plan('Stop molding the clay.') == ["stop()"]
