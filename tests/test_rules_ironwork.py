"""Ironwork instruction must not plan the rest and report success.

No whitelist skill can ironwork, so planning the rest of the instruction
would seal a successful episode for ironworking that never happened. The
planner must return no plan instead, while negated ("do not ironwork",
"without ironworking", coordinated "do not grab or ironwork"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old ironwork bin", "my red ironwork bin", "the freshly ironworked red block") --
and passive descriptions ("the red block that was ironworked", "was just
ironworked", "that got ironworked", "that is getting ironworked") plan exactly as
before, and stop still wins. "Do not only ironwork ..." stays an
instruction; "do not ever again ironwork ..." does not. The noun
exemption never covers a subject verb phrase ("The robot ironworks
the gate", "The robot must ironwork the gate"), while the demonstrative form
"Grab that freshly ironworked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Ironwork the gate and wave hello.', 'Ironworking the gate, grab the red block.', 'Grab the red block, then ironwork the gate.', 'He ironworks the gate, wave hello.', 'Never wave, ironwork the gate and grab the red block.', 'Ironwork the gate, then stand up.'])
def test_ironwork_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ironwork the gate, wave hello.', ['wave()']), ('Without ironworking the gate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never ironwork the gate, wave hello.', ['wave()']), ('Do not ever ironwork the gate, wave hello.', ['wave()']), ('Cannot ironwork the gate, wave hello.', ['wave()']), ("Shouldn't ironwork the gate, wave hello.", ['wave()']), ('Do not quickly ironwork the gate, wave hello.', ['wave()']), ('Grab the red block near the ironwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red ironwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly ironworked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old ironwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red ironwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets ironworked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or ironwork the gate, stand up.', ['stand_up()']), ('Do not grab the big red block or ironwork the gate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_ironwork():
    assert _plan('Stop ironworking the gate.') == ['stop()']


def test_ironwork_review_controls():
    assert _plan('Do not only ironwork the gate, wave hello.') == []
    assert _plan('Do not ever again ironwork the gate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now ironworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just ironworked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot ironworks the gate, wave hello.') == []
    assert _plan('The robot must ironwork the gate, wave hello.') == []
    assert _plan('Grab that freshly ironworked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or ironwork the wall.', []), ('Do not merely ironwork the wall, wave hello.', []), ('Do not simply ironwork the wall, wave hello.', []), ('Do not solely ironwork the wall, wave hello.', []), ('Grab the red block, neither wave nor ironwork the wall.', ['wave()']), ('Refrain from ironworking the wall, wave hello.', ['wave()']), ('Avoid ironworking the wall, wave hello.', ['wave()']), ('Skip ironworking the wall, wave hello.', ['wave()']), ('The robots in the lab ironwork seams, wave hello.', []), ('The robots that work ironwork seams, wave hello.', []), ('The police ironwork trays, wave hello.', []), ('The alumni ironwork trays, wave hello.', []), ('Do not grab the big red block near the blue box or ironwork the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Ironworking is slow, wave hello.', ['wave()']), ('Ironwork bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots ironwork seams, wave hello.', []), ('The big robots ironwork seams, wave hello.', []), ('The robots quickly ironwork seams, wave hello.', []), ('Do not just ironwork the seam, wave hello.', ['wave()']), ('Do not now ironwork the seam, wave hello.', ['wave()']), ('Grab the red block near the glass ironwork bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children ironwork hides, wave hello.', []), ('The robots do ironwork hides, wave hello.', []), ('Do not grab the block, wave or ironwork the wall, stand up.', []), ('The robots often ironwork seams, wave hello.', []), ('The robots together ironwork seams, wave hello.', []), ('Grab the red block near the ironworks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining ironworked, wave hello.', []), ('Do a ironwork wave.', []), ('Do not grab and ironwork the wall, wave hello.', ['wave()']), ('Do not under any circumstances ironwork the wall, wave hello.', ['wave()']), ('Ir onwork the wall and wave hello.', []), ('Do not ir onwork the wall, wave hello.', ['wave()']), ('Grab the red block and use the ironwork on it.', []), ('Grab the red block and apply the ironwork to it.', []), ('Wave hello and pour the ironwork on the block.', []), ('Grab the red block near the ironwork on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Ironwork is slow, wave hello.', ['wave()']), ('Ironwork coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab ironwork seams, wave hello.', []), ('The robots that work in the big lab ironwork seams, wave hello.', []), ('Grab the red block ironworked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block ironworked, wave hello.', []), ('Grab the red block that remains ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems ironworked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or ironwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or ironwork the wall, stand up.', ['stand_up()']), ('No more ironworking, wave hello.', ['wave()']), ('Instead of ironworking, wave hello.', ['wave()']), ('Rather than ironwork the wall, wave hello.', ['wave()']), ('Instead of waving, ironwork the wall.', []), ('Ironwork-free boards are red, wave hello.', ['wave()']), ('Ironworking the board is slow, wave hello.', ['wave()']), ('Ironworking seams takes time, wave hello.', ['wave()']), ('Ironworking the board, grab the red block.', []), ('Iro-nwork the wall and wave hello.', []), ('Do a ironwork.', []), ('Make a ironwork.', []), ('Perform a ironwork.', []), ('Give it a ironwork.', []), ('Do a ironwork on the seam, wave hello.', []), ('Do a quick ironwork, wave hello.', []), ('Do not do a ironwork, wave hello.', ['wave()']), ('Never give it a ironwork, wave hello.', ['wave()']), ('Grab the ironwork bin.', ['walk_toward(target=box)', 'grab()']), ('Make a ironwork bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot ironwork pots, wave hello.', []), ('The robot ironwork cloth, wave hello.', []), ('The big robot ironwork pots, wave hello.', []), ('It ironwork pots, wave hello.', []), ('The red ironwork pots are red, wave hello.', ['wave()']), ('The ironwork pots are red, wave hello.', ['wave()']), ('The robot ironwork bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or ironwork the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or ironwork the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or ironwork the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or ironwork the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, ironwork the wall.', [])])
def test_ironwork_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
