"""Masonry instruction must not plan the rest and report success.

No whitelist skill can masonry, so planning the rest of the instruction
would seal a successful episode for masonrying that never happened. The
planner must return no plan instead, while negated ("do not masonry",
"without masonrying", coordinated "do not grab or masonry"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old masonry bin", "my red masonry bin", "the freshly masonryed red block") --
and passive descriptions ("the red block that was masonryed", "was just
masonryed", "that got masonryed", "that is getting masonryed") plan exactly as
before, and stop still wins. "Do not only masonry ..." stays an
instruction; "do not ever again masonry ..." does not. The noun
exemption never covers a subject verb phrase ("The robot masonrys
the wall", "The robot must masonry the wall"), while the demonstrative form
"Grab that freshly masonryed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Masonry the wall and wave hello.', 'Masonrying the wall, grab the red block.', 'Grab the red block, then masonry the wall.', 'He masonrys the wall, wave hello.', 'Never wave, masonry the wall and grab the red block.', 'Masonry the wall, then stand up.'])
def test_masonry_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not masonry the wall, wave hello.', ['wave()']), ('Without masonrying the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never masonry the wall, wave hello.', ['wave()']), ('Do not ever masonry the wall, wave hello.', ['wave()']), ('Cannot masonry the wall, wave hello.', ['wave()']), ("Shouldn't masonry the wall, wave hello.", ['wave()']), ('Do not quickly masonry the wall, wave hello.', ['wave()']), ('Grab the red block near the masonry bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red masonry bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly masonryed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old masonry bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red masonry bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets masonryed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or masonry the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or masonry the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_masonry():
    assert _plan('Stop masonrying the wall.') == ['stop()']


def test_masonry_review_controls():
    assert _plan('Do not only masonry the wall, wave hello.') == []
    assert _plan('Do not ever again masonry the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now masonryed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just masonryed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot masonrys the wall, wave hello.') == []
    assert _plan('The robot must masonry the wall, wave hello.') == []
    assert _plan('Grab that freshly masonryed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or masonry the wall.', []), ('Do not merely masonry the wall, wave hello.', []), ('Do not simply masonry the wall, wave hello.', []), ('Do not solely masonry the wall, wave hello.', []), ('Grab the red block, neither wave nor masonry the wall.', ['wave()']), ('Refrain from masonrying the wall, wave hello.', ['wave()']), ('Avoid masonrying the wall, wave hello.', ['wave()']), ('Skip masonrying the wall, wave hello.', ['wave()']), ('The robots in the lab masonry seams, wave hello.', []), ('The robots that work masonry seams, wave hello.', []), ('The police masonry trays, wave hello.', []), ('The alumni masonry trays, wave hello.', []), ('Do not grab the big red block near the blue box or masonry the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Masonrying is slow, wave hello.', ['wave()']), ('Masonry bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots masonry seams, wave hello.', []), ('The big robots masonry seams, wave hello.', []), ('The robots quickly masonry seams, wave hello.', []), ('Do not just masonry the seam, wave hello.', ['wave()']), ('Do not now masonry the seam, wave hello.', ['wave()']), ('Grab the red block near the glass masonry bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children masonry hides, wave hello.', []), ('The robots do masonry hides, wave hello.', []), ('Do not grab the block, wave or masonry the wall, stand up.', []), ('The robots often masonry seams, wave hello.', []), ('The robots together masonry seams, wave hello.', []), ('Grab the red block near the masonrys.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining masonryed, wave hello.', []), ('Do a masonry wave.', []), ('Do not grab and masonry the wall, wave hello.', ['wave()']), ('Do not under any circumstances masonry the wall, wave hello.', ['wave()']), ('Ma sonry the wall and wave hello.', []), ('Do not ma sonry the wall, wave hello.', ['wave()']), ('Grab the red block and use the masonry on it.', []), ('Grab the red block and apply the masonry to it.', []), ('Wave hello and pour the masonry on the block.', []), ('Grab the red block near the masonry on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Masonry is slow, wave hello.', ['wave()']), ('Masonry coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab masonry seams, wave hello.', []), ('The robots that work in the big lab masonry seams, wave hello.', []), ('Grab the red block masonryed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block masonryed, wave hello.', []), ('Grab the red block that remains masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems masonryed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or masonry the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or masonry the wall, stand up.', ['stand_up()']), ('No more masonrying, wave hello.', ['wave()']), ('Instead of masonrying, wave hello.', ['wave()']), ('Rather than masonry the wall, wave hello.', ['wave()']), ('Instead of waving, masonry the wall.', []), ('Masonry-free boards are red, wave hello.', ['wave()']), ('Masonrying the board is slow, wave hello.', ['wave()']), ('Masonrying seams takes time, wave hello.', ['wave()']), ('Masonrying the board, grab the red block.', []), ('Mas-onry the wall and wave hello.', []), ('Do a masonry.', []), ('Make a masonry.', []), ('Perform a masonry.', []), ('Give it a masonry.', []), ('Do a masonry on the seam, wave hello.', []), ('Do a quick masonry, wave hello.', []), ('Do not do a masonry, wave hello.', ['wave()']), ('Never give it a masonry, wave hello.', ['wave()']), ('Grab the masonry bin.', ['walk_toward(target=box)', 'grab()']), ('Make a masonry bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot masonry pots, wave hello.', []), ('The robot masonry cloth, wave hello.', []), ('The big robot masonry pots, wave hello.', []), ('It masonry pots, wave hello.', []), ('The red masonry pots are red, wave hello.', ['wave()']), ('The masonry pots are red, wave hello.', ['wave()']), ('The robot masonry bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or masonry the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or masonry the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or masonry the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or masonry the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, masonry the wall.', [])])
def test_masonry_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
