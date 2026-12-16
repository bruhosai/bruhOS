"""Woodcraft instruction must not plan the rest and report success.

No whitelist skill can woodcraft, so planning the rest of the instruction
would seal a successful episode for woodcrafting that never happened. The
planner must return no plan instead, while negated ("do not woodcraft",
"without woodcrafting", coordinated "do not grab or woodcraft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old woodcraft bin", "my red woodcraft bin", "the freshly woodcrafted red block") --
and passive descriptions ("the red block that was woodcrafted", "was just
woodcrafted", "that got woodcrafted", "that is getting woodcrafted") plan exactly as
before, and stop still wins. "Do not only woodcraft ..." stays an
instruction; "do not ever again woodcraft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot woodcrafts
the chair", "The robot must woodcraft the chair"), while the demonstrative form
"Grab that freshly woodcrafted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Woodcraft the chair and wave hello.', 'Woodcrafting the chair, grab the red block.', 'Grab the red block, then woodcraft the chair.', 'He woodcrafts the chair, wave hello.', 'Never wave, woodcraft the chair and grab the red block.', 'Woodcraft the chair, then stand up.'])
def test_woodcraft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not woodcraft the chair, wave hello.', ['wave()']), ('Without woodcrafting the chair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never woodcraft the chair, wave hello.', ['wave()']), ('Do not ever woodcraft the chair, wave hello.', ['wave()']), ('Cannot woodcraft the chair, wave hello.', ['wave()']), ("Shouldn't woodcraft the chair, wave hello.", ['wave()']), ('Do not quickly woodcraft the chair, wave hello.', ['wave()']), ('Grab the red block near the woodcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red woodcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly woodcrafted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old woodcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red woodcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets woodcrafted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or woodcraft the chair, stand up.', ['stand_up()']), ('Do not grab the big red block or woodcraft the chair, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_woodcraft():
    assert _plan('Stop woodcrafting the chair.') == ['stop()']


def test_woodcraft_review_controls():
    assert _plan('Do not only woodcraft the chair, wave hello.') == []
    assert _plan('Do not ever again woodcraft the chair, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now woodcrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just woodcrafted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot woodcrafts the chair, wave hello.') == []
    assert _plan('The robot must woodcraft the chair, wave hello.') == []
    assert _plan('Grab that freshly woodcrafted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or woodcraft the wall.', []), ('Do not merely woodcraft the wall, wave hello.', []), ('Do not simply woodcraft the wall, wave hello.', []), ('Do not solely woodcraft the wall, wave hello.', []), ('Grab the red block, neither wave nor woodcraft the wall.', ['wave()']), ('Refrain from woodcrafting the wall, wave hello.', ['wave()']), ('Avoid woodcrafting the wall, wave hello.', ['wave()']), ('Skip woodcrafting the wall, wave hello.', ['wave()']), ('The robots in the lab woodcraft seams, wave hello.', []), ('The robots that work woodcraft seams, wave hello.', []), ('The police woodcraft trays, wave hello.', []), ('The alumni woodcraft trays, wave hello.', []), ('Do not grab the big red block near the blue box or woodcraft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Woodcrafting is slow, wave hello.', ['wave()']), ('Woodcraft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots woodcraft seams, wave hello.', []), ('The big robots woodcraft seams, wave hello.', []), ('The robots quickly woodcraft seams, wave hello.', []), ('Do not just woodcraft the seam, wave hello.', ['wave()']), ('Do not now woodcraft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass woodcraft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children woodcraft hides, wave hello.', []), ('The robots do woodcraft hides, wave hello.', []), ('Do not grab the block, wave or woodcraft the wall, stand up.', []), ('The robots often woodcraft seams, wave hello.', []), ('The robots together woodcraft seams, wave hello.', []), ('Grab the red block near the woodcrafts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining woodcrafted, wave hello.', []), ('Do a woodcraft wave.', []), ('Do not grab and woodcraft the wall, wave hello.', ['wave()']), ('Do not under any circumstances woodcraft the wall, wave hello.', ['wave()']), ('Wo odcraft the wall and wave hello.', []), ('Do not wo odcraft the wall, wave hello.', ['wave()']), ('Grab the red block and use the woodcraft on it.', []), ('Grab the red block and apply the woodcraft to it.', []), ('Wave hello and pour the woodcraft on the block.', []), ('Grab the red block near the woodcraft on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Woodcraft is slow, wave hello.', ['wave()']), ('Woodcraft coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab woodcraft seams, wave hello.', []), ('The robots that work in the big lab woodcraft seams, wave hello.', []), ('Grab the red block woodcrafted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block woodcrafted, wave hello.', []), ('Grab the red block that remains woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems woodcrafted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or woodcraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or woodcraft the wall, stand up.', ['stand_up()']), ('No more woodcrafting, wave hello.', ['wave()']), ('Instead of woodcrafting, wave hello.', ['wave()']), ('Rather than woodcraft the wall, wave hello.', ['wave()']), ('Instead of waving, woodcraft the wall.', []), ('Woodcraft-free boards are red, wave hello.', ['wave()']), ('Woodcrafting the board is slow, wave hello.', ['wave()']), ('Woodcrafting seams takes time, wave hello.', ['wave()']), ('Woodcrafting the board, grab the red block.', []), ('Woo-dcraft the wall and wave hello.', []), ('Do a woodcraft.', []), ('Make a woodcraft.', []), ('Perform a woodcraft.', []), ('Give it a woodcraft.', []), ('Do a woodcraft on the seam, wave hello.', []), ('Do a quick woodcraft, wave hello.', []), ('Do not do a woodcraft, wave hello.', ['wave()']), ('Never give it a woodcraft, wave hello.', ['wave()']), ('Grab the woodcraft bin.', ['walk_toward(target=box)', 'grab()']), ('Make a woodcraft bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot woodcraft pots, wave hello.', []), ('The robot woodcraft cloth, wave hello.', []), ('The big robot woodcraft pots, wave hello.', []), ('It woodcraft pots, wave hello.', []), ('The red woodcraft pots are red, wave hello.', ['wave()']), ('The woodcraft pots are red, wave hello.', ['wave()']), ('The robot woodcraft bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or woodcraft the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or woodcraft the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or woodcraft the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or woodcraft the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, woodcraft the wall.', [])])
def test_woodcraft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
