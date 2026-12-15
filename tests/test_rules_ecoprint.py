"""Ecoprint instruction must not plan the rest and report success.

No whitelist skill can ecoprint, so planning the rest of the instruction
would seal a successful episode for ecoprinting that never happened. The
planner must return no plan instead, while negated ("do not ecoprint",
"without ecoprinting", coordinated "do not grab or ecoprint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ecoprint bin", "my red ecoprint bin", "the freshly ecoprinted red block") --
and passive descriptions ("the red block that was ecoprinted", "was just
ecoprinted", "that got ecoprinted", "that is getting ecoprinted") plan exactly as
before, and stop still wins. "Do not only ecoprint ..." stays an
instruction; "do not ever again ecoprint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ecoprints
the cloth", "The robot must ecoprint the cloth"), while the demonstrative form
"Grab that freshly ecoprinted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ecoprint the cloth and wave hello.', 'Ecoprinting the cloth, grab the red block.', 'Grab the red block, then ecoprint the cloth.', 'He ecoprints the cloth, wave hello.', 'Never wave, ecoprint the cloth and grab the red block.', 'Ecoprint the cloth, then stand up.'])
def test_ecoprint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ecoprint the cloth, wave hello.', ['wave()']), ('Without ecoprinting the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ecoprint the cloth, wave hello.', ['wave()']), ('Do not ever ecoprint the cloth, wave hello.', ['wave()']), ('Cannot ecoprint the cloth, wave hello.', ['wave()']), ("Shouldn't ecoprint the cloth, wave hello.", ['wave()']), ('Do not quickly ecoprint the cloth, wave hello.', ['wave()']), ('Grab the red block near the ecoprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ecoprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ecoprinted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ecoprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ecoprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ecoprinted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ecoprint the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or ecoprint the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ecoprint():
    assert _plan('Stop ecoprinting the cloth.') == ['stop()']


def test_ecoprint_review_controls():
    assert _plan('Do not only ecoprint the cloth, wave hello.') == []
    assert _plan('Do not ever again ecoprint the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ecoprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ecoprinted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ecoprints the cloth, wave hello.') == []
    assert _plan('The robot must ecoprint the cloth, wave hello.') == []
    assert _plan('Grab that freshly ecoprinted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ecoprint the wall.', []), ('Do not merely ecoprint the wall, wave hello.', []), ('Do not simply ecoprint the wall, wave hello.', []), ('Do not solely ecoprint the wall, wave hello.', []), ('Grab the red block, neither wave nor ecoprint the wall.', ['wave()']), ('Refrain from ecoprinting the wall, wave hello.', ['wave()']), ('Avoid ecoprinting the wall, wave hello.', ['wave()']), ('Skip ecoprinting the wall, wave hello.', ['wave()']), ('The robots in the lab ecoprint seams, wave hello.', []), ('The robots that work ecoprint seams, wave hello.', []), ('The police ecoprint trays, wave hello.', []), ('The alumni ecoprint trays, wave hello.', []), ('Do not grab the big red block near the blue box or ecoprint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ecoprinted.', ['walk_toward(target=red_block)', 'grab()']), ('Ecoprinting is slow, wave hello.', ['wave()']), ('Ecoprint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ecoprint seams, wave hello.', []), ('The big robots ecoprint seams, wave hello.', []), ('The robots quickly ecoprint seams, wave hello.', []), ('Do not just ecoprint the seam, wave hello.', ['wave()']), ('Do not now ecoprint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ecoprint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ecoprint hides, wave hello.', []), ('The robots do ecoprint hides, wave hello.', []), ('Do not grab the block, wave or ecoprint the wall, stand up.', []), ('The robots often ecoprint seams, wave hello.', []), ('The robots together ecoprint seams, wave hello.', [])])
def test_ecoprint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
