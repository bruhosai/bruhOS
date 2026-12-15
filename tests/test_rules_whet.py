"""Whet instruction must not plan the rest and report success.

No whitelist skill can whet, so planning the rest of the instruction
would seal a successful episode for whetting that never happened. The
planner must return no plan instead, while negated ("do not whet",
"without whetting", coordinated "do not grab or whet"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old whet bin", "my red whet bin", "the freshly whetted red block") --
and passive descriptions ("the red block that was whetted", "was just
whetted", "that got whetted", "that is getting whetted") plan exactly as
before, and stop still wins. "Do not only whet ..." stays an
instruction; "do not ever again whet ..." does not. The noun
exemption never covers a subject verb phrase ("The robot whets
the blade", "The robot must whet the blade"), while the demonstrative form
"Grab that freshly whetted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Whet the blade and wave hello.', 'Whetting the blade, grab the red block.', 'Grab the red block, then whet the blade.', 'He whets the blade, wave hello.', 'Never wave, whet the blade and grab the red block.', 'Whet the blade, then stand up.'])
def test_whet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not whet the blade, wave hello.', ['wave()']), ('Without whetting the blade, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never whet the blade, wave hello.', ['wave()']), ('Do not ever whet the blade, wave hello.', ['wave()']), ('Cannot whet the blade, wave hello.', ['wave()']), ("Shouldn't whet the blade, wave hello.", ['wave()']), ('Do not quickly whet the blade, wave hello.', ['wave()']), ('Grab the red block near the whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly whetted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets whetted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or whet the blade, stand up.', ['stand_up()']), ('Do not grab the big red block or whet the blade, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_whet():
    assert _plan('Stop whetting the blade.') == ['stop()']


def test_whet_review_controls():
    assert _plan('Do not only whet the blade, wave hello.') == []
    assert _plan('Do not ever again whet the blade, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now whetted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just whetted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot whets the blade, wave hello.') == []
    assert _plan('The robot must whet the blade, wave hello.') == []
    assert _plan('Grab that freshly whetted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whet the wall.', []), ('Do not merely whet the wall, wave hello.', []), ('Do not simply whet the wall, wave hello.', []), ('Do not solely whet the wall, wave hello.', []), ('Do not grab or whet the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whet the wall, wave hello.', ['wave()']), ('The robots whet seams, wave hello.', []), ('The big robots whet seams, wave hello.', []), ('The robots quickly whet seams, wave hello.', []), ('Do not just whet the seam, wave hello.', ['wave()']), ('Do not now whet the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whet hides, wave hello.', []), ('The robots do whet hides, wave hello.', []), ('Do not grab the block, wave or whet the wall, stand up.', [])])
def test_whet_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whet the wall.', []), ('Do not merely whet the wall, wave hello.', []), ('Do not simply whet the wall, wave hello.', []), ('Do not solely whet the wall, wave hello.', []), ('Do not grab or whet the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whet the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor whet the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from whetting the wall, wave hello.', ['wave()']), ('Avoid whetting the wall, wave hello.', ['wave()']), ('Skip whetting the wall, wave hello.', ['wave()']), ('The robots whet seams, wave hello.', []), ('The big robots whet seams, wave hello.', []), ('The robots quickly whet seams, wave hello.', []), ('Do not just whet the seam, wave hello.', ['wave()']), ('Do not now whet the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whet hides, wave hello.', []), ('The robots do whet hides, wave hello.', []), ('Do not grab the block, wave or whet the wall, stand up.', []), ('The robots often whet seams, wave hello.', []), ('The robots together whet seams, wave hello.', [])])
def test_whet_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or whet the wall.', []), ('Do not merely whet the wall, wave hello.', []), ('Do not simply whet the wall, wave hello.', []), ('Do not solely whet the wall, wave hello.', []), ('Do not grab or whet the wall, wave hello.', ['wave()']), ('Do not grab the big red block or whet the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor whet the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from whetting the wall, wave hello.', ['wave()']), ('Avoid whetting the wall, wave hello.', ['wave()']), ('Skip whetting the wall, wave hello.', ['wave()']), ('The robots in the lab whet seams, wave hello.', []), ('The robots that work whet seams, wave hello.', []), ('The police whet trays, wave hello.', []), ('The alumni whet trays, wave hello.', []), ('Do not grab the big red block near the blue box or whet the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Whetting is slow, wave hello.', ['wave()']), ('Whet bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the whets.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining whetted, wave hello.', []), ('Do a whet wave.', []), ('Do not grab and whet the wall, wave hello.', ['wave()']), ('Do not under any circumstances whet the wall, wave hello.', ['wave()']), ('Wh et the wall and wave hello.', []), ('Do not wh et the wall, wave hello.', ['wave()']), ('Grab the red block and use the whet on it.', []), ('Grab the red block and apply the whet to it.', []), ('Wave hello and pour the whet on the block.', []), ('Grab the red block near the whet on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Whet is slow, wave hello.', ['wave()']), ('Whet coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab whet seams, wave hello.', []), ('The robots that work in the big lab whet seams, wave hello.', []), ('Grab the red block whetted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block whetted, wave hello.', []), ('Grab the red block that remains whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems whetted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or whet the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or whet the wall, stand up.', ['stand_up()']), ('No more whetting, wave hello.', ['wave()']), ('Instead of whetting, wave hello.', ['wave()']), ('Rather than whet the wall, wave hello.', ['wave()']), ('Instead of waving, whet the wall.', []), ('Whet-free boards are red, wave hello.', ['wave()']), ('Whetting the board is slow, wave hello.', ['wave()']), ('Whetting seams takes time, wave hello.', ['wave()']), ('Whetting the board, grab the red block.', []), ('Whe-t the wall and wave hello.', []), ('Grab the red block whetted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block whetted, wave hello.', []), ('The robots whet seams, wave hello.', []), ('The big robots whet seams, wave hello.', []), ('The robots quickly whet seams, wave hello.', []), ('Do not just whet the seam, wave hello.', ['wave()']), ('Do not now whet the seam, wave hello.', ['wave()']), ('Grab the red block near the glass whet bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children whet hides, wave hello.', []), ('The robots do whet hides, wave hello.', []), ('Do not grab the block, wave or whet the wall, stand up.', []), ('The robots often whet seams, wave hello.', []), ('The robots together whet seams, wave hello.', [])])
def test_whet_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
