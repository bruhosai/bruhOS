"""Metalwork instruction must not plan the rest and report success.

No whitelist skill can metalwork, so planning the rest of the instruction
would seal a successful episode for metalworking that never happened. The
planner must return no plan instead, while negated ("do not metalwork",
"without metalworking", coordinated "do not grab or metalwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old metalwork bin", "my red metalwork bin", "the freshly metalworked red block") --
and passive descriptions ("the red block that was metalworked", "was just
metalworked", "that got metalworked", "that is getting metalworked") plan exactly as
before, and stop still wins. "Do not only metalwork ..." stays an
instruction; "do not ever again metalwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot metalworks
the gate", "The robot must metalwork the gate"), while the demonstrative form
"Grab that freshly metalworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Metalwork the gate and wave hello.', 'Metalworking the gate, grab the red block.', 'Grab the red block, then metalwork the gate.', 'He metalworks the gate, wave hello.', 'Never wave, metalwork the gate and grab the red block.', 'Metalwork the gate, then stand up.'])
def test_metalwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not metalwork the gate, wave hello.', ['wave()']), ('Without metalworking the gate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never metalwork the gate, wave hello.', ['wave()']), ('Do not ever metalwork the gate, wave hello.', ['wave()']), ('Cannot metalwork the gate, wave hello.', ['wave()']), ("Shouldn't metalwork the gate, wave hello.", ['wave()']), ('Do not quickly metalwork the gate, wave hello.', ['wave()']), ('Grab the red block near the metalwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red metalwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly metalworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old metalwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red metalwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets metalworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or metalwork the gate, stand up.', ['stand_up()']), ('Do not grab the big red block or metalwork the gate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_metalwork():
    assert _plan('Stop metalworking the gate.') == ['stop()']


def test_metalwork_review_controls():
    assert _plan('Do not only metalwork the gate, wave hello.') == []
    assert _plan('Do not ever again metalwork the gate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now metalworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just metalworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot metalworks the gate, wave hello.') == []
    assert _plan('The robot must metalwork the gate, wave hello.') == []
    assert _plan('Grab that freshly metalworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or metalwork the wall.', []), ('Do not merely metalwork the wall, wave hello.', []), ('Do not simply metalwork the wall, wave hello.', []), ('Do not solely metalwork the wall, wave hello.', []), ('Grab the red block, neither wave nor metalwork the wall.', ['wave()']), ('Refrain from metalworking the wall, wave hello.', ['wave()']), ('Avoid metalworking the wall, wave hello.', ['wave()']), ('Skip metalworking the wall, wave hello.', ['wave()']), ('The robots in the lab metalwork seams, wave hello.', []), ('The robots that work metalwork seams, wave hello.', []), ('The police metalwork trays, wave hello.', []), ('The alumni metalwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or metalwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Metalworking is slow, wave hello.', ['wave()']), ('Metalwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots metalwork seams, wave hello.', []), ('The big robots metalwork seams, wave hello.', []), ('The robots quickly metalwork seams, wave hello.', []), ('Do not just metalwork the seam, wave hello.', ['wave()']), ('Do not now metalwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass metalwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children metalwork hides, wave hello.', []), ('The robots do metalwork hides, wave hello.', []), ('Do not grab the block, wave or metalwork the wall, stand up.', []), ('The robots often metalwork seams, wave hello.', []), ('The robots together metalwork seams, wave hello.', []), ('Grab the red block near the metalworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining metalworked, wave hello.', []), ('Do a metalwork wave.', []), ('Do not grab and metalwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances metalwork the wall, wave hello.', ['wave()']), ('Me talwork the wall and wave hello.', []), ('Do not me talwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the metalwork on it.', []), ('Grab the red block and apply the metalwork to it.', []), ('Wave hello and pour the metalwork on the block.', []), ('Grab the red block near the metalwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Metalwork is slow, wave hello.', ['wave()']), ('Metalwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab metalwork seams, wave hello.', []), ('The robots that work in the big lab metalwork seams, wave hello.', []), ('Grab the red block metalworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block metalworked, wave hello.', []), ('Grab the red block that remains metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems metalworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or metalwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or metalwork the wall, stand up.', ['stand_up()']), ('No more metalworking, wave hello.', ['wave()']), ('Instead of metalworking, wave hello.', ['wave()']), ('Rather than metalwork the wall, wave hello.', ['wave()']), ('Instead of waving, metalwork the wall.', []), ('Metalwork-free boards are red, wave hello.', ['wave()']), ('Metalworking the board is slow, wave hello.', ['wave()']), ('Metalworking seams takes time, wave hello.', ['wave()']), ('Metalworking the board, grab the red block.', []), ('Met-alwork the wall and wave hello.', []), ('Do a metalwork.', []), ('Make a metalwork.', []), ('Perform a metalwork.', []), ('Give it a metalwork.', []), ('Do a metalwork on the seam, wave hello.', []), ('Do a quick metalwork, wave hello.', []), ('Do not do a metalwork, wave hello.', ['wave()']), ('Never give it a metalwork, wave hello.', ['wave()']), ('Grab the metalwork bin.', ['walk_toward(target=box)', 'grab()']), ('Make a metalwork bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot metalwork pots, wave hello.', []), ('The robot metalwork cloth, wave hello.', []), ('The big robot metalwork pots, wave hello.', []), ('It metalwork pots, wave hello.', []), ('The red metalwork pots are red, wave hello.', ['wave()']), ('The metalwork pots are red, wave hello.', ['wave()']), ('The robot metalwork bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or metalwork the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or metalwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or metalwork the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or metalwork the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, metalwork the wall.', [])])
def test_metalwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
