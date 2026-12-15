"""Leatherwork instruction must not plan the rest and report success.

No whitelist skill can leatherwork, so planning the rest of the instruction
would seal a successful episode for leatherworking that never happened. The
planner must return no plan instead, while negated ("do not leatherwork",
"without leatherworking", coordinated "do not grab or leatherwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old leatherwork bin", "my red leatherwork bin", "the freshly leatherworked red block") --
and passive descriptions ("the red block that was leatherworked", "was just
leatherworked", "that got leatherworked", "that is getting leatherworked") plan exactly as
before, and stop still wins. "Do not only leatherwork ..." stays an
instruction; "do not ever again leatherwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot leatherworks
the belt", "The robot must leatherwork the belt"), while the demonstrative form
"Grab that freshly leatherworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Leatherwork the belt and wave hello.', 'Leatherworking the belt, grab the red block.', 'Grab the red block, then leatherwork the belt.', 'He leatherworks the belt, wave hello.', 'Never wave, leatherwork the belt and grab the red block.', 'Leatherwork the belt, then stand up.'])
def test_leatherwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not leatherwork the belt, wave hello.', ['wave()']), ('Without leatherworking the belt, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never leatherwork the belt, wave hello.', ['wave()']), ('Do not ever leatherwork the belt, wave hello.', ['wave()']), ('Cannot leatherwork the belt, wave hello.', ['wave()']), ("Shouldn't leatherwork the belt, wave hello.", ['wave()']), ('Do not quickly leatherwork the belt, wave hello.', ['wave()']), ('Grab the red block near the leatherwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red leatherwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly leatherworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old leatherwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red leatherwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets leatherworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or leatherwork the belt, stand up.', ['stand_up()']), ('Do not grab the big red block or leatherwork the belt, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_leatherwork():
    assert _plan('Stop leatherworking the belt.') == ['stop()']


def test_leatherwork_review_controls():
    assert _plan('Do not only leatherwork the belt, wave hello.') == []
    assert _plan('Do not ever again leatherwork the belt, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now leatherworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just leatherworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot leatherworks the belt, wave hello.') == []
    assert _plan('The robot must leatherwork the belt, wave hello.') == []
    assert _plan('Grab that freshly leatherworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or leatherwork the wall.', []), ('Do not merely leatherwork the wall, wave hello.', []), ('Do not simply leatherwork the wall, wave hello.', []), ('Do not solely leatherwork the wall, wave hello.', []), ('Grab the red block, neither wave nor leatherwork the wall.', ['wave()']), ('Refrain from leatherworking the wall, wave hello.', ['wave()']), ('Avoid leatherworking the wall, wave hello.', ['wave()']), ('Skip leatherworking the wall, wave hello.', ['wave()']), ('The robots in the lab leatherwork seams, wave hello.', []), ('The robots that work leatherwork seams, wave hello.', []), ('The police leatherwork trays, wave hello.', []), ('The alumni leatherwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or leatherwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Leatherworking is slow, wave hello.', ['wave()']), ('Leatherwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots leatherwork seams, wave hello.', []), ('The big robots leatherwork seams, wave hello.', []), ('The robots quickly leatherwork seams, wave hello.', []), ('Do not just leatherwork the seam, wave hello.', ['wave()']), ('Do not now leatherwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass leatherwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children leatherwork hides, wave hello.', []), ('The robots do leatherwork hides, wave hello.', []), ('Do not grab the block, wave or leatherwork the wall, stand up.', []), ('The robots often leatherwork seams, wave hello.', []), ('The robots together leatherwork seams, wave hello.', []), ('Grab the red block near the leatherworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining leatherworked, wave hello.', []), ('Do a leatherwork wave.', []), ('Do not grab and leatherwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances leatherwork the wall, wave hello.', ['wave()']), ('Le atherwork the wall and wave hello.', []), ('Do not le atherwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the leatherwork on it.', []), ('Grab the red block and apply the leatherwork to it.', []), ('Wave hello and pour the leatherwork on the block.', []), ('Grab the red block near the leatherwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Leatherwork is slow, wave hello.', ['wave()']), ('Leatherwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab leatherwork seams, wave hello.', []), ('The robots that work in the big lab leatherwork seams, wave hello.', []), ('Grab the red block leatherworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block leatherworked, wave hello.', []), ('Grab the red block that remains leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems leatherworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or leatherwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or leatherwork the wall, stand up.', ['stand_up()']), ('No more leatherworking, wave hello.', ['wave()']), ('Instead of leatherworking, wave hello.', ['wave()']), ('Rather than leatherwork the wall, wave hello.', ['wave()']), ('Instead of waving, leatherwork the wall.', []), ('Leatherwork-free boards are red, wave hello.', ['wave()']), ('Leatherworking the board is slow, wave hello.', ['wave()']), ('Leatherworking seams takes time, wave hello.', ['wave()']), ('Leatherworking the board, grab the red block.', []), ('Lea-therwork the wall and wave hello.', []), ('Do a leatherwork.', []), ('Make a leatherwork.', []), ('Perform a leatherwork.', []), ('Give it a leatherwork.', []), ('Do a leatherwork on the seam, wave hello.', []), ('Do a quick leatherwork, wave hello.', []), ('Do not do a leatherwork, wave hello.', ['wave()']), ('Never give it a leatherwork, wave hello.', ['wave()']), ('Grab the leatherwork bin.', ['walk_toward(target=box)', 'grab()']), ('Make a leatherwork bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot leatherwork pots, wave hello.', []), ('The robot leatherwork cloth, wave hello.', []), ('The big robot leatherwork pots, wave hello.', []), ('It leatherwork pots, wave hello.', []), ('The red leatherwork pots are red, wave hello.', ['wave()']), ('The leatherwork pots are red, wave hello.', ['wave()']), ('The robot leatherwork bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or leatherwork the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or leatherwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or leatherwork the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or leatherwork the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, leatherwork the wall.', [])])
def test_leatherwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
