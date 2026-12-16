"""Pleat instruction must not plan the rest and report success.

No whitelist skill can pleat, so planning the rest of the instruction
would seal a successful episode for pleating that never happened. The
planner must return no plan instead, while negated ("do not pleat",
"without pleating", coordinated "do not grab or pleat"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
pleat bin", "my red pleat bin", "the freshly pleated red block") --
and passive descriptions ("the red block that was pleated", "was just
pleated", "that got pleated", "that is getting pleated") plan exactly as
before, and stop still wins. "Do not only pleat ..." stays an
instruction; "do not ever again pleat ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pleat the skirt and wave hello.', 'Pleating the skirt, grab the red block.', 'Grab the red block, then pleat the skirt.', 'He pleats the skirt, wave hello.', 'Never wave, pleat the skirt and grab the red block.', 'Pleat the skirt, then stand up.'])
def test_pleat_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pleat the skirt, wave hello.', ['wave()']), ('Without pleating the skirt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pleat the skirt, wave hello.', ['wave()']), ('Do not ever pleat the skirt, wave hello.', ['wave()']), ('Cannot pleat the skirt, wave hello.', ['wave()']), ("Shouldn't pleat the skirt, wave hello.", ['wave()']), ('Do not quickly pleat the skirt, wave hello.', ['wave()']), ('Grab the red block near the pleat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pleat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pleated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new pleat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pleat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pleated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pleated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pleated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pleated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pleated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pleat the skirt, stand up.', ['stand_up()']), ('Do not grab the big red block or pleat the skirt, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pleat():
    assert _plan('Stop pleating the skirt.') == ['stop()']


def test_pleat_review_controls():
    assert _plan('Do not only pleat the skirt, wave hello.') == []
    assert _plan('Do not ever again pleat the skirt, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright pleat bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now pleated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pleated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got pleated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again pleat the skirt, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot pleats the skirt, wave hello.', []), ('The robot must pleat the skirt, wave hello.', []), ('My robot pleats the skirt, wave hello.', []), ('Grab that freshly pleated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again pleat the skirt, wave hello.', ['wave()']), ('Do not only pleat the skirt, wave hello.', []), ('Grab the red block near the big shiny new red pleat bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just pleated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now pleated.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pleat_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pleat the wall.', []), ('Do not merely pleat the wall, wave hello.', []), ('Do not simply pleat the wall, wave hello.', []), ('Do not grab or pleat the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pleat the wall, wave hello.', ['wave()']), ('The robots pleat seams, wave hello.', []), ('The big robots pleat seams, wave hello.', []), ('The robots quickly pleat seams, wave hello.', []), ('Do not just pleat the seam, wave hello.', ['wave()']), ('Do not now pleat the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pleat bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pleat_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
