"""Pottery instruction must not plan the rest and report success.

No whitelist skill can pottery, so planning the rest of the instruction
would seal a successful episode for potterying that never happened. The
planner must return no plan instead, while negated ("do not pottery",
"without potterying", coordinated "do not grab or pottery"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pottery bin", "my red pottery bin", "the freshly potteryed red block") --
and passive descriptions ("the red block that was potteryed", "was just
potteryed", "that got potteryed", "that is getting potteryed") plan exactly as
before, and stop still wins. "Do not only pottery ..." stays an
instruction; "do not ever again pottery ..." does not. The noun
exemption never covers a subject verb phrase ("The robot potterys
the bowl", "The robot must pottery the bowl"), while the demonstrative form
"Grab that freshly potteryed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pottery the bowl and wave hello.', 'Potterying the bowl, grab the red block.', 'Grab the red block, then pottery the bowl.', 'He potterys the bowl, wave hello.', 'Never wave, pottery the bowl and grab the red block.', 'Pottery the bowl, then stand up.'])
def test_pottery_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pottery the bowl, wave hello.', ['wave()']), ('Without potterying the bowl, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pottery the bowl, wave hello.', ['wave()']), ('Do not ever pottery the bowl, wave hello.', ['wave()']), ('Cannot pottery the bowl, wave hello.', ['wave()']), ("Shouldn't pottery the bowl, wave hello.", ['wave()']), ('Do not quickly pottery the bowl, wave hello.', ['wave()']), ('Grab the red block near the pottery bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pottery bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly potteryed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pottery bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pottery bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets potteryed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pottery the bowl, stand up.', ['stand_up()']), ('Do not grab the big red block or pottery the bowl, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pottery():
    assert _plan('Stop potterying the bowl.') == ['stop()']


def test_pottery_review_controls():
    assert _plan('Do not only pottery the bowl, wave hello.') == []
    assert _plan('Do not ever again pottery the bowl, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now potteryed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just potteryed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot potterys the bowl, wave hello.') == []
    assert _plan('The robot must pottery the bowl, wave hello.') == []
    assert _plan('Grab that freshly potteryed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pottery the wall.', []), ('Do not merely pottery the wall, wave hello.', []), ('Do not simply pottery the wall, wave hello.', []), ('Do not solely pottery the wall, wave hello.', []), ('Grab the red block, neither wave nor pottery the wall.', ['wave()']), ('Refrain from potterying the wall, wave hello.', ['wave()']), ('Avoid potterying the wall, wave hello.', ['wave()']), ('Skip potterying the wall, wave hello.', ['wave()']), ('The robots in the lab pottery seams, wave hello.', []), ('The robots that work pottery seams, wave hello.', []), ('The police pottery trays, wave hello.', []), ('The alumni pottery trays, wave hello.', []), ('Do not grab the big red block near the blue box or pottery the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Potterying is slow, wave hello.', ['wave()']), ('Pottery bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots pottery seams, wave hello.', []), ('The big robots pottery seams, wave hello.', []), ('The robots quickly pottery seams, wave hello.', []), ('Do not just pottery the seam, wave hello.', ['wave()']), ('Do not now pottery the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pottery bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pottery hides, wave hello.', []), ('The robots do pottery hides, wave hello.', []), ('Do not grab the block, wave or pottery the wall, stand up.', []), ('The robots often pottery seams, wave hello.', []), ('The robots together pottery seams, wave hello.', []), ('Grab the red block near the potterys.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining potteryed, wave hello.', []), ('Do a pottery wave.', []), ('Do not grab and pottery the wall, wave hello.', ['wave()']), ('Do not under any circumstances pottery the wall, wave hello.', ['wave()']), ('Po ttery the wall and wave hello.', []), ('Do not po ttery the wall, wave hello.', ['wave()']), ('Grab the red block and use the pottery on it.', []), ('Grab the red block and apply the pottery to it.', []), ('Wave hello and pour the pottery on the block.', []), ('Grab the red block near the pottery on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Pottery is slow, wave hello.', ['wave()']), ('Pottery coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab pottery seams, wave hello.', []), ('The robots that work in the big lab pottery seams, wave hello.', []), ('Grab the red block potteryed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block potteryed, wave hello.', []), ('Grab the red block that remains potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems potteryed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or pottery the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or pottery the wall, stand up.', ['stand_up()']), ('No more potterying, wave hello.', ['wave()']), ('Instead of potterying, wave hello.', ['wave()']), ('Rather than pottery the wall, wave hello.', ['wave()']), ('Instead of waving, pottery the wall.', []), ('Pottery-free boards are red, wave hello.', ['wave()']), ('Potterying the board is slow, wave hello.', ['wave()']), ('Potterying seams takes time, wave hello.', ['wave()']), ('Potterying the board, grab the red block.', []), ('Pot-tery the wall and wave hello.', []), ('Do a pottery.', []), ('Make a pottery.', []), ('Perform a pottery.', []), ('Give it a pottery.', []), ('Do a pottery on the seam, wave hello.', []), ('Do a quick pottery, wave hello.', []), ('Do not do a pottery, wave hello.', ['wave()']), ('Never give it a pottery, wave hello.', ['wave()']), ('Grab the pottery bin.', ['walk_toward(target=box)', 'grab()']), ('Make a pottery bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot pottery pots, wave hello.', []), ('The robot pottery cloth, wave hello.', []), ('The big robot pottery pots, wave hello.', []), ('It pottery pots, wave hello.', []), ('The red pottery pots are red, wave hello.', ['wave()']), ('The pottery pots are red, wave hello.', ['wave()']), ('The robot pottery bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or pottery the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or pottery the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or pottery the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or pottery the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, pottery the wall.', [])])
def test_pottery_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
