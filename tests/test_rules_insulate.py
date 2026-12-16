"""Insulate instruction must not plan the rest and report success.

No whitelist skill can insulate, so planning the rest of the instruction
would seal a successful episode for insulating that never happened. The
planner must return no plan instead, while negated ("do not insulate",
"without insulating", coordinated "do not grab or insulate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
insulate bin", "my red insulate bin", "the freshly insulated red block") --
and passive descriptions ("the red block that was insulated", "was freshly
insulated") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Insulate the attic and wave hello.', 'Insulating the attic, grab the red block.', 'Grab the red block, then insulate the attic.', 'He insulates the attic, wave hello.', 'Never wave, insulate the attic and grab the red block.', 'Insulate the attic, then stand up.'])
def test_insulate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not insulate the attic, wave hello.', ['wave()']), ('Without insulating the attic, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never insulate the attic, wave hello.', ['wave()']), ('Do not ever insulate the attic, wave hello.', ['wave()']), ('Cannot insulate the attic, wave hello.', ['wave()']), ("Shouldn't insulate the attic, wave hello.", ['wave()']), ('Do not quickly insulate the attic, wave hello.', ['wave()']), ('Grab the red block near the insulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red insulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly insulated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new insulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red insulate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was insulated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly insulated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or insulate the attic, stand up.', ['stand_up()']), ('Do not grab the big red block or insulate the attic, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_insulate():
    assert _plan('Stop insulating the attic.') == ['stop()']


def test_insulate_not_only_is_an_instruction():
    assert _plan('Not only Insulate the cabinet, also wave hello.') == []


def test_insulate_four_modifier_noun_now_and_gets_passive_controls():
    assert _plan('Grab the red block near the big red shiny new insulate bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now insulated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that gets insulated.') == ['walk_toward(target=red_block)', 'grab()']
