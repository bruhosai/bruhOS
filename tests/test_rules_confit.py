"""Confit instruction must not plan the rest and report success.

No whitelist skill can confit, so planning the rest of the instruction
would seal a successful episode for confiting that never happened. The
planner must return no plan instead, while negated ("do not confit",
"without confiting", coordinated "do not grab or confit"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old confit bin", "my red confit bin", "the freshly confited red block") --
and passive descriptions ("the red block that was confited", "was just
confited", "that got confited", "that is getting confited") plan exactly as
before, and stop still wins. "Do not only confit ..." stays an
instruction; "do not ever again confit ..." does not. The noun
exemption never covers a subject verb phrase ("The robot confits
the duck", "The robot must confit the duck"), while the demonstrative form
"Grab that freshly confited red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Confit the duck and wave hello.', 'Confiting the duck, grab the red block.', 'Grab the red block, then confit the duck.', 'He confits the duck, wave hello.', 'Never wave, confit the duck and grab the red block.', 'Confit the duck, then stand up.'])
def test_confit_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not confit the duck, wave hello.', ['wave()']), ('Without confiting the duck, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never confit the duck, wave hello.', ['wave()']), ('Do not ever confit the duck, wave hello.', ['wave()']), ('Cannot confit the duck, wave hello.', ['wave()']), ("Shouldn't confit the duck, wave hello.", ['wave()']), ('Do not quickly confit the duck, wave hello.', ['wave()']), ('Grab the red block near the confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly confited red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was confited.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly confited.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got confited.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets confited every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting confited.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or confit the duck, stand up.', ['stand_up()']), ('Do not grab the big red block or confit the duck, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_confit():
    assert _plan('Stop confiting the duck.') == ['stop()']


def test_confit_review_controls():
    assert _plan('Do not only confit the duck, wave hello.') == []
    assert _plan('Do not ever again confit the duck, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now confited.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just confited.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot confits the duck, wave hello.') == []
    assert _plan('The robot must confit the duck, wave hello.') == []
    assert _plan('Grab that freshly confited red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or confit the wall.', []), ('Do not merely confit the wall, wave hello.', []), ('Do not simply confit the wall, wave hello.', []), ('Do not solely confit the wall, wave hello.', []), ('Do not grab or confit the wall, wave hello.', ['wave()']), ('Do not grab the big red block or confit the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor confit the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from confiting the wall, wave hello.', ['wave()']), ('Avoid confiting the wall, wave hello.', ['wave()']), ('Skip confiting the wall, wave hello.', ['wave()']), ('The robots confit seams, wave hello.', []), ('The big robots confit seams, wave hello.', []), ('The robots quickly confit seams, wave hello.', []), ('Do not just confit the seam, wave hello.', ['wave()']), ('Do not now confit the seam, wave hello.', ['wave()']), ('Grab the red block near the glass confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children confit hides, wave hello.', []), ('The robots do confit hides, wave hello.', []), ('Do not grab the block, wave or confit the wall, stand up.', [])])
def test_confit_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or confit the wall.', []), ('Do not merely confit the wall, wave hello.', []), ('Do not simply confit the wall, wave hello.', []), ('Do not solely confit the wall, wave hello.', []), ('Do not grab or confit the wall, wave hello.', ['wave()']), ('Do not grab the big red block or confit the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor confit the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from confiting the wall, wave hello.', ['wave()']), ('Avoid confiting the wall, wave hello.', ['wave()']), ('Skip confiting the wall, wave hello.', ['wave()']), ('The robots in the lab confit seams, wave hello.', []), ('The robots that work confit seams, wave hello.', []), ('The police confit trays, wave hello.', []), ('The alumni confit trays, wave hello.', []), ('Do not grab the big red block near the blue box or confit the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly confited.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently confited.', ['walk_toward(target=red_block)', 'grab()']), ('Confiting is slow, wave hello.', ['wave()']), ('Confit bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots confit seams, wave hello.', []), ('The big robots confit seams, wave hello.', []), ('The robots quickly confit seams, wave hello.', []), ('Do not just confit the seam, wave hello.', ['wave()']), ('Do not now confit the seam, wave hello.', ['wave()']), ('Grab the red block near the glass confit bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children confit hides, wave hello.', []), ('The robots do confit hides, wave hello.', []), ('Do not grab the block, wave or confit the wall, stand up.', []), ('The robots often confit seams, wave hello.', []), ('The robots together confit seams, wave hello.', [])])
def test_confit_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
