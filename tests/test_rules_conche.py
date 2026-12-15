"""Conche instruction must not plan the rest and report success.

No whitelist skill can conche, so planning the rest of the instruction
would seal a successful episode for conching that never happened. The
planner must return no plan instead, while negated ("do not conche",
"without conching", coordinated "do not grab or conche"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old conche bin", "my red conche bin", "the freshly conched red block") --
and passive descriptions ("the red block that was conched", "was just
conched", "that got conched", "that is getting conched") plan exactly as
before, and stop still wins. "Do not only conche ..." stays an
instruction; "do not ever again conche ..." does not. The noun
exemption never covers a subject verb phrase ("The robot conches
the chocolate", "The robot must conche the chocolate"), while the demonstrative form
"Grab that freshly conched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Conche the chocolate and wave hello.', 'Conching the chocolate, grab the red block.', 'Grab the red block, then conche the chocolate.', 'He conches the chocolate, wave hello.', 'Never wave, conche the chocolate and grab the red block.', 'Conche the chocolate, then stand up.'])
def test_conche_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not conche the chocolate, wave hello.', ['wave()']), ('Without conching the chocolate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never conche the chocolate, wave hello.', ['wave()']), ('Do not ever conche the chocolate, wave hello.', ['wave()']), ('Cannot conche the chocolate, wave hello.', ['wave()']), ("Shouldn't conche the chocolate, wave hello.", ['wave()']), ('Do not quickly conche the chocolate, wave hello.', ['wave()']), ('Grab the red block near the conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly conched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was conched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly conched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got conched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets conched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting conched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or conche the chocolate, stand up.', ['stand_up()']), ('Do not grab the big red block or conche the chocolate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_conche():
    assert _plan('Stop conching the chocolate.') == ['stop()']


def test_conche_review_controls():
    assert _plan('Do not only conche the chocolate, wave hello.') == []
    assert _plan('Do not ever again conche the chocolate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now conched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just conched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot conches the chocolate, wave hello.') == []
    assert _plan('The robot must conche the chocolate, wave hello.') == []
    assert _plan('Grab that freshly conched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or conche the wall.', []), ('Do not merely conche the wall, wave hello.', []), ('Do not simply conche the wall, wave hello.', []), ('Do not solely conche the wall, wave hello.', []), ('Do not grab or conche the wall, wave hello.', ['wave()']), ('Do not grab the big red block or conche the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor conche the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from conching the wall, wave hello.', ['wave()']), ('Avoid conching the wall, wave hello.', ['wave()']), ('Skip conching the wall, wave hello.', ['wave()']), ('The robots in the lab conche seams, wave hello.', []), ('The robots that work conche seams, wave hello.', []), ('The police conche trays, wave hello.', []), ('The alumni conche trays, wave hello.', []), ('Do not grab the big red block near the blue box or conche the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly conched.', ['walk_toward(target=red_block)', 'grab()']), ('The robots conche seams, wave hello.', []), ('The big robots conche seams, wave hello.', []), ('The robots quickly conche seams, wave hello.', []), ('Do not just conche the seam, wave hello.', ['wave()']), ('Do not now conche the seam, wave hello.', ['wave()']), ('Grab the red block near the glass conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children conche hides, wave hello.', []), ('The robots do conche hides, wave hello.', []), ('Do not grab the block, wave or conche the wall, stand up.', []), ('The robots often conche seams, wave hello.', []), ('The robots together conche seams, wave hello.', [])])
def test_conche_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or conche the wall.', []), ('Do not merely conche the wall, wave hello.', []), ('Do not simply conche the wall, wave hello.', []), ('Do not solely conche the wall, wave hello.', []), ('Do not grab or conche the wall, wave hello.', ['wave()']), ('Do not grab the big red block or conche the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor conche the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from conching the wall, wave hello.', ['wave()']), ('Avoid conching the wall, wave hello.', ['wave()']), ('Skip conching the wall, wave hello.', ['wave()']), ('The robots in the lab conche seams, wave hello.', []), ('The robots that work conche seams, wave hello.', []), ('The police conche trays, wave hello.', []), ('The alumni conche trays, wave hello.', []), ('Do not grab the big red block near the blue box or conche the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly conched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently conched.', ['walk_toward(target=red_block)', 'grab()']), ('Conching is slow, wave hello.', ['wave()']), ('Conche bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the conches.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining conched, wave hello.', []), ('Do a conche wave.', []), ('Do not grab and conche the wall, wave hello.', ['wave()']), ('Do not under any circumstances conche the wall, wave hello.', ['wave()']), ('Co nche the wall and wave hello.', []), ('Do not co nche the wall, wave hello.', ['wave()']), ('Grab the red block and use the conche on it.', []), ('Grab the red block and apply the conche to it.', []), ('Wave hello and pour the conche on the block.', []), ('Grab the red block near the conche on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots conche seams, wave hello.', []), ('The big robots conche seams, wave hello.', []), ('The robots quickly conche seams, wave hello.', []), ('Do not just conche the seam, wave hello.', ['wave()']), ('Do not now conche the seam, wave hello.', ['wave()']), ('Grab the red block near the glass conche bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children conche hides, wave hello.', []), ('The robots do conche hides, wave hello.', []), ('Do not grab the block, wave or conche the wall, stand up.', []), ('The robots often conche seams, wave hello.', []), ('The robots together conche seams, wave hello.', [])])
def test_conche_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
