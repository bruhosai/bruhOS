"""Smash instruction must not plan the rest and report success.

No whitelist skill can smash, so planning the rest of the instruction
would seal a successful episode for smashing that never happened. The
planner must return no plan instead, while negated ("do not smash",
"without smashing") and noun/adjective uses -- including modified ones
("the red smash bin", "the freshly smashed red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Smash the vase and wave hello.', 'Smashing the vase, grab the red block.', 'Grab the red block, then smash the vase.', 'He smashes the vase, wave hello.', 'Never wave, smash the vase and grab the red block.', 'Smash the vase, then stand up.'])
def test_smash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not smash the vase, wave hello.', ['wave()']), ('Without smashing the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never smash the vase, wave hello.', ['wave()']), ('Do not ever smash the vase, wave hello.', ['wave()']), ('Cannot smash the vase, wave hello.', ['wave()']), ("Shouldn't smash the vase, wave hello.", ['wave()']), ('Do not quickly smash the vase, wave hello.', ['wave()']), ('Grab the red block near the smash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red smash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly smashed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was smashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly smashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new smash bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_smash():
    assert _plan('Stop smashing the vase.') == ['stop()']
