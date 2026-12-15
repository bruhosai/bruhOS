"""Latchhook instruction must not plan the rest and report success.

No whitelist skill can latchhook, so planning the rest of the instruction
would seal a successful episode for latchhooking that never happened. The
planner must return no plan instead, while negated ("do not latchhook",
"without latchhooking", coordinated "do not grab or latchhook"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old latchhook bin", "my red latchhook bin", "the freshly latchhooked red block") --
and passive descriptions ("the red block that was latchhooked", "was just
latchhooked", "that got latchhooked", "that is getting latchhooked") plan exactly as
before, and stop still wins. "Do not only latchhook ..." stays an
instruction; "do not ever again latchhook ..." does not. The noun
exemption never covers a subject verb phrase ("The robot latchhooks
the rug", "The robot must latchhook the rug"), while the demonstrative form
"Grab that freshly latchhooked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Latchhook the rug and wave hello.', 'Latchhooking the rug, grab the red block.', 'Grab the red block, then latchhook the rug.', 'He latchhooks the rug, wave hello.', 'Never wave, latchhook the rug and grab the red block.', 'Latchhook the rug, then stand up.'])
def test_latchhook_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not latchhook the rug, wave hello.', ['wave()']), ('Without latchhooking the rug, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never latchhook the rug, wave hello.', ['wave()']), ('Do not ever latchhook the rug, wave hello.', ['wave()']), ('Cannot latchhook the rug, wave hello.', ['wave()']), ("Shouldn't latchhook the rug, wave hello.", ['wave()']), ('Do not quickly latchhook the rug, wave hello.', ['wave()']), ('Grab the red block near the latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly latchhooked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets latchhooked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or latchhook the rug, stand up.', ['stand_up()']), ('Do not grab the big red block or latchhook the rug, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_latchhook():
    assert _plan('Stop latchhooking the rug.') == ['stop()']


def test_latchhook_review_controls():
    assert _plan('Do not only latchhook the rug, wave hello.') == []
    assert _plan('Do not ever again latchhook the rug, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now latchhooked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just latchhooked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot latchhooks the rug, wave hello.') == []
    assert _plan('The robot must latchhook the rug, wave hello.') == []
    assert _plan('Grab that freshly latchhooked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or latchhook the wall.', []), ('Do not merely latchhook the wall, wave hello.', []), ('Do not simply latchhook the wall, wave hello.', []), ('Do not solely latchhook the wall, wave hello.', []), ('Grab the red block, neither wave nor latchhook the wall.', ['wave()']), ('Refrain from latchhooking the wall, wave hello.', ['wave()']), ('Avoid latchhooking the wall, wave hello.', ['wave()']), ('Skip latchhooking the wall, wave hello.', ['wave()']), ('The robots in the lab latchhook seams, wave hello.', []), ('The robots that work latchhook seams, wave hello.', []), ('The police latchhook trays, wave hello.', []), ('The alumni latchhook trays, wave hello.', []), ('Do not grab the big red block near the blue box or latchhook the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Latchhooking is slow, wave hello.', ['wave()']), ('Latchhook bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots latchhook seams, wave hello.', []), ('The big robots latchhook seams, wave hello.', []), ('The robots quickly latchhook seams, wave hello.', []), ('Do not just latchhook the seam, wave hello.', ['wave()']), ('Do not now latchhook the seam, wave hello.', ['wave()']), ('Grab the red block near the glass latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children latchhook hides, wave hello.', []), ('The robots do latchhook hides, wave hello.', []), ('Do not grab the block, wave or latchhook the wall, stand up.', []), ('The robots often latchhook seams, wave hello.', []), ('The robots together latchhook seams, wave hello.', [])])
def test_latchhook_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or latchhook the wall.', []), ('Do not merely latchhook the wall, wave hello.', []), ('Do not simply latchhook the wall, wave hello.', []), ('Do not solely latchhook the wall, wave hello.', []), ('Do not grab or latchhook the wall, wave hello.', ['wave()']), ('Do not grab the big red block or latchhook the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor latchhook the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from latchhooking the wall, wave hello.', ['wave()']), ('Avoid latchhooking the wall, wave hello.', ['wave()']), ('Skip latchhooking the wall, wave hello.', ['wave()']), ('The robots in the lab latchhook seams, wave hello.', []), ('The robots that work latchhook seams, wave hello.', []), ('The police latchhook trays, wave hello.', []), ('The alumni latchhook trays, wave hello.', []), ('Do not grab the big red block near the blue box or latchhook the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Latchhooking is slow, wave hello.', ['wave()']), ('Latchhook bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the latchhooks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining latchhooked, wave hello.', []), ('Do a latchhook wave.', []), ('Do not grab and latchhook the wall, wave hello.', ['wave()']), ('Do not under any circumstances latchhook the wall, wave hello.', ['wave()']), ('La tchhook the wall and wave hello.', []), ('Do not la tchhook the wall, wave hello.', ['wave()']), ('Grab the red block and use the latchhook on it.', []), ('Grab the red block and apply the latchhook to it.', []), ('Wave hello and pour the latchhook on the block.', []), ('Grab the red block near the latchhook on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Latchhook is slow, wave hello.', ['wave()']), ('Latchhook coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab latchhook seams, wave hello.', []), ('The robots that work in the big lab latchhook seams, wave hello.', []), ('Grab the red block latchhooked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block latchhooked, wave hello.', []), ('Grab the red block that remains latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems latchhooked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or latchhook the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or latchhook the wall, stand up.', ['stand_up()']), ('No more latchhooking, wave hello.', ['wave()']), ('Instead of latchhooking, wave hello.', ['wave()']), ('Rather than latchhook the wall, wave hello.', ['wave()']), ('Instead of waving, latchhook the wall.', []), ('Latchhook-free boards are red, wave hello.', ['wave()']), ('The robots latchhook seams, wave hello.', []), ('The big robots latchhook seams, wave hello.', []), ('The robots quickly latchhook seams, wave hello.', []), ('Do not just latchhook the seam, wave hello.', ['wave()']), ('Do not now latchhook the seam, wave hello.', ['wave()']), ('Grab the red block near the glass latchhook bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children latchhook hides, wave hello.', []), ('The robots do latchhook hides, wave hello.', []), ('Do not grab the block, wave or latchhook the wall, stand up.', []), ('The robots often latchhook seams, wave hello.', []), ('The robots together latchhook seams, wave hello.', [])])
def test_latchhook_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
