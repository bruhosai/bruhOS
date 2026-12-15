"""Edgeglue instruction must not plan the rest and report success.

No whitelist skill can edgeglue, so planning the rest of the instruction
would seal a successful episode for edgegluing that never happened. The
planner must return no plan instead, while negated ("do not edgeglue",
"without edgegluing", coordinated "do not grab or edgeglue"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old edgeglue bin", "my red edgeglue bin", "the freshly edgeglued red block") --
and passive descriptions ("the red block that was edgeglued", "was just
edgeglued", "that got edgeglued", "that is getting edgeglued") plan exactly as
before, and stop still wins. "Do not only edgeglue ..." stays an
instruction; "do not ever again edgeglue ..." does not. The noun
exemption never covers a subject verb phrase ("The robot edgeglues
the boards", "The robot must edgeglue the boards"), while the demonstrative form
"Grab that freshly edgeglued red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Edgeglue the boards and wave hello.', 'Edgegluing the boards, grab the red block.', 'Grab the red block, then edgeglue the boards.', 'He edgeglues the boards, wave hello.', 'Never wave, edgeglue the boards and grab the red block.', 'Edgeglue the boards, then stand up.'])
def test_edgeglue_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not edgeglue the boards, wave hello.', ['wave()']), ('Without edgegluing the boards, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never edgeglue the boards, wave hello.', ['wave()']), ('Do not ever edgeglue the boards, wave hello.', ['wave()']), ('Cannot edgeglue the boards, wave hello.', ['wave()']), ("Shouldn't edgeglue the boards, wave hello.", ['wave()']), ('Do not quickly edgeglue the boards, wave hello.', ['wave()']), ('Grab the red block near the edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly edgeglued red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets edgeglued every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or edgeglue the boards, stand up.', ['stand_up()']), ('Do not grab the big red block or edgeglue the boards, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_edgeglue():
    assert _plan('Stop edgegluing the boards.') == ['stop()']


def test_edgeglue_review_controls():
    assert _plan('Do not only edgeglue the boards, wave hello.') == []
    assert _plan('Do not ever again edgeglue the boards, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now edgeglued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just edgeglued.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot edgeglues the boards, wave hello.') == []
    assert _plan('The robot must edgeglue the boards, wave hello.') == []
    assert _plan('Grab that freshly edgeglued red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or edgeglue the wall.', []), ('Do not merely edgeglue the wall, wave hello.', []), ('Do not simply edgeglue the wall, wave hello.', []), ('Do not solely edgeglue the wall, wave hello.', []), ('Grab the red block, neither wave nor edgeglue the wall.', ['wave()']), ('Refrain from edgegluing the wall, wave hello.', ['wave()']), ('Avoid edgegluing the wall, wave hello.', ['wave()']), ('Skip edgegluing the wall, wave hello.', ['wave()']), ('The robots in the lab edgeglue seams, wave hello.', []), ('The robots that work edgeglue seams, wave hello.', []), ('The police edgeglue trays, wave hello.', []), ('The alumni edgeglue trays, wave hello.', []), ('Do not grab the big red block near the blue box or edgeglue the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Edgegluing is slow, wave hello.', ['wave()']), ('Edgeglue bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots edgeglue seams, wave hello.', []), ('The big robots edgeglue seams, wave hello.', []), ('The robots quickly edgeglue seams, wave hello.', []), ('Do not just edgeglue the seam, wave hello.', ['wave()']), ('Do not now edgeglue the seam, wave hello.', ['wave()']), ('Grab the red block near the glass edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children edgeglue hides, wave hello.', []), ('The robots do edgeglue hides, wave hello.', []), ('Do not grab the block, wave or edgeglue the wall, stand up.', []), ('The robots often edgeglue seams, wave hello.', []), ('The robots together edgeglue seams, wave hello.', [])])
def test_edgeglue_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or edgeglue the wall.', []), ('Do not merely edgeglue the wall, wave hello.', []), ('Do not simply edgeglue the wall, wave hello.', []), ('Do not solely edgeglue the wall, wave hello.', []), ('Do not grab or edgeglue the wall, wave hello.', ['wave()']), ('Do not grab the big red block or edgeglue the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor edgeglue the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from edgegluing the wall, wave hello.', ['wave()']), ('Avoid edgegluing the wall, wave hello.', ['wave()']), ('Skip edgegluing the wall, wave hello.', ['wave()']), ('The robots in the lab edgeglue seams, wave hello.', []), ('The robots that work edgeglue seams, wave hello.', []), ('The police edgeglue trays, wave hello.', []), ('The alumni edgeglue trays, wave hello.', []), ('Do not grab the big red block near the blue box or edgeglue the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Edgegluing is slow, wave hello.', ['wave()']), ('Edgeglue bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the edgeglues.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining edgeglued, wave hello.', []), ('Do a edgeglue wave.', []), ('Do not grab and edgeglue the wall, wave hello.', ['wave()']), ('Do not under any circumstances edgeglue the wall, wave hello.', ['wave()']), ('Ed geglue the wall and wave hello.', []), ('Do not ed geglue the wall, wave hello.', ['wave()']), ('Grab the red block and use the edgeglue on it.', []), ('Grab the red block and apply the edgeglue to it.', []), ('Wave hello and pour the edgeglue on the block.', []), ('Grab the red block near the edgeglue on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Edgeglue is slow, wave hello.', ['wave()']), ('Edgeglue coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab edgeglue seams, wave hello.', []), ('The robots that work in the big lab edgeglue seams, wave hello.', []), ('Grab the red block edgeglued yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block edgeglued, wave hello.', []), ('Grab the red block that remains edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems edgeglued.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or edgeglue the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or edgeglue the wall, stand up.', ['stand_up()']), ('No more edgegluing, wave hello.', ['wave()']), ('Instead of edgegluing, wave hello.', ['wave()']), ('Rather than edgeglue the wall, wave hello.', ['wave()']), ('Instead of waving, edgeglue the wall.', []), ('Edgeglue-free boards are red, wave hello.', ['wave()']), ('The robots edgeglue seams, wave hello.', []), ('The big robots edgeglue seams, wave hello.', []), ('The robots quickly edgeglue seams, wave hello.', []), ('Do not just edgeglue the seam, wave hello.', ['wave()']), ('Do not now edgeglue the seam, wave hello.', ['wave()']), ('Grab the red block near the glass edgeglue bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children edgeglue hides, wave hello.', []), ('The robots do edgeglue hides, wave hello.', []), ('Do not grab the block, wave or edgeglue the wall, stand up.', []), ('The robots often edgeglue seams, wave hello.', []), ('The robots together edgeglue seams, wave hello.', [])])
def test_edgeglue_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
