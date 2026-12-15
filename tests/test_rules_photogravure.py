"""Photogravure instruction must not plan the rest and report success.

No whitelist skill can photogravure, so planning the rest of the instruction
would seal a successful episode for photogravuring that never happened. The
planner must return no plan instead, while negated ("do not photogravure",
"without photogravuring", coordinated "do not grab or photogravure"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old photogravure bin", "my red photogravure bin", "the freshly photogravured red block") --
and passive descriptions ("the red block that was photogravured", "was just
photogravured", "that got photogravured", "that is getting photogravured") plan exactly as
before, and stop still wins. "Do not only photogravure ..." stays an
instruction; "do not ever again photogravure ..." does not. The noun
exemption never covers a subject verb phrase ("The robot photogravures
the plate", "The robot must photogravure the plate"), while the demonstrative form
"Grab that freshly photogravured red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Photogravure the plate and wave hello.', 'Photogravuring the plate, grab the red block.', 'Grab the red block, then photogravure the plate.', 'He photogravures the plate, wave hello.', 'Never wave, photogravure the plate and grab the red block.', 'Photogravure the plate, then stand up.'])
def test_photogravure_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not photogravure the plate, wave hello.', ['wave()']), ('Without photogravuring the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never photogravure the plate, wave hello.', ['wave()']), ('Do not ever photogravure the plate, wave hello.', ['wave()']), ('Cannot photogravure the plate, wave hello.', ['wave()']), ("Shouldn't photogravure the plate, wave hello.", ['wave()']), ('Do not quickly photogravure the plate, wave hello.', ['wave()']), ('Grab the red block near the photogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red photogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly photogravured red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old photogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red photogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets photogravured every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or photogravure the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or photogravure the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_photogravure():
    assert _plan('Stop photogravuring the plate.') == ['stop()']


def test_photogravure_review_controls():
    assert _plan('Do not only photogravure the plate, wave hello.') == []
    assert _plan('Do not ever again photogravure the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now photogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just photogravured.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot photogravures the plate, wave hello.') == []
    assert _plan('The robot must photogravure the plate, wave hello.') == []
    assert _plan('Grab that freshly photogravured red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or photogravure the wall.', []), ('Do not merely photogravure the wall, wave hello.', []), ('Do not simply photogravure the wall, wave hello.', []), ('Do not solely photogravure the wall, wave hello.', []), ('Grab the red block, neither wave nor photogravure the wall.', ['wave()']), ('Refrain from photogravuring the wall, wave hello.', ['wave()']), ('Avoid photogravuring the wall, wave hello.', ['wave()']), ('Skip photogravuring the wall, wave hello.', ['wave()']), ('The robots in the lab photogravure seams, wave hello.', []), ('The robots that work photogravure seams, wave hello.', []), ('The police photogravure trays, wave hello.', []), ('The alumni photogravure trays, wave hello.', []), ('Do not grab the big red block near the blue box or photogravure the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently photogravured.', ['walk_toward(target=red_block)', 'grab()']), ('Photogravuring is slow, wave hello.', ['wave()']), ('Photogravure bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots photogravure seams, wave hello.', []), ('The big robots photogravure seams, wave hello.', []), ('The robots quickly photogravure seams, wave hello.', []), ('Do not just photogravure the seam, wave hello.', ['wave()']), ('Do not now photogravure the seam, wave hello.', ['wave()']), ('Grab the red block near the glass photogravure bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children photogravure hides, wave hello.', []), ('The robots do photogravure hides, wave hello.', []), ('Do not grab the block, wave or photogravure the wall, stand up.', []), ('The robots often photogravure seams, wave hello.', []), ('The robots together photogravure seams, wave hello.', [])])
def test_photogravure_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
