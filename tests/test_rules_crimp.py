"""Crimp instruction must not plan the rest and report success.

No whitelist skill can crimp, so planning the rest of the instruction
would seal a successful episode for crimping that never happened. The
planner must return no plan instead, while negated ("do not crimp",
"without crimping") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crimp the cable and wave hello.', 'Crimping the cable, grab the red block.', 'Grab the red block, then crimp the cable.', 'He crimps the cable, wave hello.', 'Never wave, crimp the cable and grab the red block.', 'Crimp the cable, then stand up.', 'After you crimped the cable, wave hello.'])
def test_crimp_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crimp the cable, wave hello.', ['wave()']), ('Without crimping the cable, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crimp the cable, wave hello.', ['wave()']), ('Do not ever crimp the cable, wave hello.', ['wave()']), ('Cannot crimp the cable, wave hello.', ['wave()']), ("Shouldn't crimp the cable, wave hello.", ['wave()']), ('Do not quickly crimp the cable, wave hello.', ['wave()']), ('Grab the crimped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the crimp.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crimp():
    assert _plan("Stop crimping the cable.") == ["stop()"]
