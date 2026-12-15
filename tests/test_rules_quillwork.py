"""Quillwork instruction must not plan the rest and report success.

No whitelist skill can quillwork, so planning the rest of the instruction
would seal a successful episode for quillworking that never happened. The
planner must return no plan instead, while negated ("do not quillwork",
"without quillworking", coordinated "do not grab or quillwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old quillwork bin", "my red quillwork bin", "the freshly quillworked red block") --
and passive descriptions ("the red block that was quillworked", "was just
quillworked", "that got quillworked", "that is getting quillworked") plan exactly as
before, and stop still wins. "Do not only quillwork ..." stays an
instruction; "do not ever again quillwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot quillworks
the panel", "The robot must quillwork the panel"), while the demonstrative form
"Grab that freshly quillworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Quillwork the panel and wave hello.', 'Quillworking the panel, grab the red block.', 'Grab the red block, then quillwork the panel.', 'He quillworks the panel, wave hello.', 'Never wave, quillwork the panel and grab the red block.', 'Quillwork the panel, then stand up.'])
def test_quillwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not quillwork the panel, wave hello.', ['wave()']), ('Without quillworking the panel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never quillwork the panel, wave hello.', ['wave()']), ('Do not ever quillwork the panel, wave hello.', ['wave()']), ('Cannot quillwork the panel, wave hello.', ['wave()']), ("Shouldn't quillwork the panel, wave hello.", ['wave()']), ('Do not quickly quillwork the panel, wave hello.', ['wave()']), ('Grab the red block near the quillwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red quillwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly quillworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old quillwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red quillwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets quillworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or quillwork the panel, stand up.', ['stand_up()']), ('Do not grab the big red block or quillwork the panel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_quillwork():
    assert _plan('Stop quillworking the panel.') == ['stop()']


def test_quillwork_review_controls():
    assert _plan('Do not only quillwork the panel, wave hello.') == []
    assert _plan('Do not ever again quillwork the panel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now quillworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just quillworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot quillworks the panel, wave hello.') == []
    assert _plan('The robot must quillwork the panel, wave hello.') == []
    assert _plan('Grab that freshly quillworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or quillwork the wall.', []), ('Do not merely quillwork the wall, wave hello.', []), ('Do not simply quillwork the wall, wave hello.', []), ('Do not solely quillwork the wall, wave hello.', []), ('Grab the red block, neither wave nor quillwork the wall.', ['wave()']), ('Refrain from quillworking the wall, wave hello.', ['wave()']), ('Avoid quillworking the wall, wave hello.', ['wave()']), ('Skip quillworking the wall, wave hello.', ['wave()']), ('The robots in the lab quillwork seams, wave hello.', []), ('The robots that work quillwork seams, wave hello.', []), ('The police quillwork trays, wave hello.', []), ('The alumni quillwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or quillwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Quillworking is slow, wave hello.', ['wave()']), ('Quillwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots quillwork seams, wave hello.', []), ('The big robots quillwork seams, wave hello.', []), ('The robots quickly quillwork seams, wave hello.', []), ('Do not just quillwork the seam, wave hello.', ['wave()']), ('Do not now quillwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass quillwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children quillwork hides, wave hello.', []), ('The robots do quillwork hides, wave hello.', []), ('Do not grab the block, wave or quillwork the wall, stand up.', []), ('The robots often quillwork seams, wave hello.', []), ('The robots together quillwork seams, wave hello.', []), ('Grab the red block near the quillworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining quillworked, wave hello.', []), ('Do a quillwork wave.', []), ('Do not grab and quillwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances quillwork the wall, wave hello.', ['wave()']), ('Qu illwork the wall and wave hello.', []), ('Do not qu illwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the quillwork on it.', []), ('Grab the red block and apply the quillwork to it.', []), ('Wave hello and pour the quillwork on the block.', []), ('Grab the red block near the quillwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Quillwork is slow, wave hello.', ['wave()']), ('Quillwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab quillwork seams, wave hello.', []), ('The robots that work in the big lab quillwork seams, wave hello.', []), ('Grab the red block quillworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block quillworked, wave hello.', []), ('Grab the red block that remains quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems quillworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or quillwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or quillwork the wall, stand up.', ['stand_up()']), ('No more quillworking, wave hello.', ['wave()']), ('Instead of quillworking, wave hello.', ['wave()']), ('Rather than quillwork the wall, wave hello.', ['wave()']), ('Instead of waving, quillwork the wall.', []), ('Quillwork-free boards are red, wave hello.', ['wave()']), ('Quillworking the board is slow, wave hello.', ['wave()']), ('Quillworking seams takes time, wave hello.', ['wave()']), ('Quillworking the board, grab the red block.', []), ('Qui-llwork the wall and wave hello.', []), ('Do a quillwork.', []), ('Make a quillwork.', []), ('Perform a quillwork.', []), ('Give it a quillwork.', []), ('Do a quillwork on the seam, wave hello.', []), ('Do a quick quillwork, wave hello.', []), ('Do not do a quillwork, wave hello.', ['wave()']), ('Never give it a quillwork, wave hello.', ['wave()']), ('Grab the quillwork bin.', ['walk_toward(target=box)', 'grab()']), ('Make a quillwork bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot quillwork pots, wave hello.', []), ('The robot quillwork cloth, wave hello.', []), ('The big robot quillwork pots, wave hello.', []), ('It quillwork pots, wave hello.', []), ('The red quillwork pots are red, wave hello.', ['wave()']), ('The quillwork pots are red, wave hello.', ['wave()']), ('The robot quillwork bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or quillwork the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or quillwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or quillwork the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or quillwork the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, quillwork the wall.', [])])
def test_quillwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
