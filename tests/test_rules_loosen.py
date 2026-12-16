"""Loosen instruction must not plan the rest and report success.

No whitelist skill can loosen, so planning the rest of the instruction
would seal a successful episode for loosening that never happened. The
planner must return no plan instead, while negated ("do not loosen",
"without loosening", coordinated "do not grab or loosen"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
loosen bin", "my red loosen bin", "the freshly loosened red block") --
and passive descriptions ("the red block that was loosened", "was freshly
loosened") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Loosen the bolt and wave hello.', 'Loosening the bolt, grab the red block.', 'Grab the red block, then loosen the bolt.', 'He loosens the bolt, wave hello.', 'Never wave, loosen the bolt and grab the red block.', 'Loosen the bolt, then stand up.'])
def test_loosen_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not loosen the bolt, wave hello.', ['wave()']), ('Without loosening the bolt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never loosen the bolt, wave hello.', ['wave()']), ('Do not ever loosen the bolt, wave hello.', ['wave()']), ('Cannot loosen the bolt, wave hello.', ['wave()']), ("Shouldn't loosen the bolt, wave hello.", ['wave()']), ('Do not quickly loosen the bolt, wave hello.', ['wave()']), ('Grab the red block near the loosen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red loosen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly loosened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new loosen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red loosen bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was loosened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly loosened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or loosen the bolt, stand up.', ['stand_up()']), ('Grab the red block that gets loosened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or loosen the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_loosen():
    assert _plan('Stop loosening the bolt.') == ['stop()']
