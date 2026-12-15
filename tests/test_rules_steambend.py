"""Steambend instruction must not plan the rest and report success.

No whitelist skill can steambend, so planning the rest of the instruction
would seal a successful episode for steambending that never happened. The
planner must return no plan instead, while negated ("do not steambend",
"without steambending", coordinated "do not grab or steambend"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old steambend bin", "my red steambend bin", "the freshly steambent red block") --
and passive descriptions ("the red block that was steambent", "was just
steambent", "that got steambent", "that is getting steambent") plan exactly as
before, and stop still wins. "Do not only steambend ..." stays an
instruction; "do not ever again steambend ..." does not. The noun
exemption never covers a subject verb phrase ("The robot steambends
the strip", "The robot must steambend the strip"), while the demonstrative form
"Grab that freshly steambent red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Steambend the strip and wave hello.', 'Steambending the strip, grab the red block.', 'Grab the red block, then steambend the strip.', 'He steambends the strip, wave hello.', 'Never wave, steambend the strip and grab the red block.', 'Steambend the strip, then stand up.'])
def test_steambend_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not steambend the strip, wave hello.', ['wave()']), ('Without steambending the strip, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never steambend the strip, wave hello.', ['wave()']), ('Do not ever steambend the strip, wave hello.', ['wave()']), ('Cannot steambend the strip, wave hello.', ['wave()']), ("Shouldn't steambend the strip, wave hello.", ['wave()']), ('Do not quickly steambend the strip, wave hello.', ['wave()']), ('Grab the red block near the steambend bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red steambend bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly steambent red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old steambend bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red steambend bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets steambent every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or steambend the strip, stand up.', ['stand_up()']), ('Do not grab the big red block or steambend the strip, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_steambend():
    assert _plan('Stop steambending the strip.') == ['stop()']


def test_steambend_review_controls():
    assert _plan('Do not only steambend the strip, wave hello.') == []
    assert _plan('Do not ever again steambend the strip, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now steambent.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just steambent.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot steambends the strip, wave hello.') == []
    assert _plan('The robot must steambend the strip, wave hello.') == []
    assert _plan('Grab that freshly steambent red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or steambend the wall.', []), ('Do not merely steambend the wall, wave hello.', []), ('Do not simply steambend the wall, wave hello.', []), ('Do not solely steambend the wall, wave hello.', []), ('Grab the red block, neither wave nor steambend the wall.', ['wave()']), ('Refrain from steambending the wall, wave hello.', ['wave()']), ('Avoid steambending the wall, wave hello.', ['wave()']), ('Skip steambending the wall, wave hello.', ['wave()']), ('The robots in the lab steambend seams, wave hello.', []), ('The robots that work steambend seams, wave hello.', []), ('The police steambend trays, wave hello.', []), ('The alumni steambend trays, wave hello.', []), ('Do not grab the big red block near the blue box or steambend the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Steambending is slow, wave hello.', ['wave()']), ('Steambend bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots steambend seams, wave hello.', []), ('The big robots steambend seams, wave hello.', []), ('The robots quickly steambend seams, wave hello.', []), ('Do not just steambend the seam, wave hello.', ['wave()']), ('Do not now steambend the seam, wave hello.', ['wave()']), ('Grab the red block near the glass steambend bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children steambend hides, wave hello.', []), ('The robots do steambend hides, wave hello.', []), ('Do not grab the block, wave or steambend the wall, stand up.', []), ('The robots often steambend seams, wave hello.', []), ('The robots together steambend seams, wave hello.', []), ('Grab the red block near the steambends.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining steambended, wave hello.', []), ('Do a steambend wave.', []), ('Do not grab and steambend the wall, wave hello.', ['wave()']), ('Do not under any circumstances steambend the wall, wave hello.', ['wave()']), ('St eambend the wall and wave hello.', []), ('Do not st eambend the wall, wave hello.', ['wave()']), ('Grab the red block and use the steambend on it.', []), ('Grab the red block and apply the steambend to it.', []), ('Wave hello and pour the steambend on the block.', []), ('Grab the red block near the steambend on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Steambend is slow, wave hello.', ['wave()']), ('Steambend coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab steambend seams, wave hello.', []), ('The robots that work in the big lab steambend seams, wave hello.', []), ('Grab the red block steambent yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block steambended, wave hello.', []), ('Grab the red block that remains steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems steambent.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or steambend the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or steambend the wall, stand up.', ['stand_up()']), ('No more steambending, wave hello.', ['wave()']), ('Instead of steambending, wave hello.', ['wave()']), ('Rather than steambend the wall, wave hello.', ['wave()']), ('Instead of waving, steambend the wall.', []), ('Steambend-free boards are red, wave hello.', ['wave()']), ('Steambending the board is slow, wave hello.', ['wave()']), ('Steambending seams takes time, wave hello.', ['wave()']), ('Steambending the board, grab the red block.', []), ('Ste-ambend the wall and wave hello.', [])])
def test_steambend_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
