"""Saddlestitch instruction must not plan the rest and report success.

No whitelist skill can saddlestitch, so planning the rest of the instruction
would seal a successful episode for saddlestitching that never happened. The
planner must return no plan instead, while negated ("do not saddlestitch",
"without saddlestitching", coordinated "do not grab or saddlestitch"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old saddlestitch bin", "my red saddlestitch bin", "the freshly saddlestitched red block") --
and passive descriptions ("the red block that was saddlestitched", "was just
saddlestitched", "that got saddlestitched", "that is getting saddlestitched") plan exactly as
before, and stop still wins. "Do not only saddlestitch ..." stays an
instruction; "do not ever again saddlestitch ..." does not. The noun
exemption never covers a subject verb phrase ("The robot saddlestitches
the leather", "The robot must saddlestitch the leather"), while the demonstrative form
"Grab that freshly saddlestitched red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Saddlestitch the leather and wave hello.', 'Saddlestitching the leather, grab the red block.', 'Grab the red block, then saddlestitch the leather.', 'He saddlestitches the leather, wave hello.', 'Never wave, saddlestitch the leather and grab the red block.', 'Saddlestitch the leather, then stand up.'])
def test_saddlestitch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not saddlestitch the leather, wave hello.', ['wave()']), ('Without saddlestitching the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never saddlestitch the leather, wave hello.', ['wave()']), ('Do not ever saddlestitch the leather, wave hello.', ['wave()']), ('Cannot saddlestitch the leather, wave hello.', ['wave()']), ("Shouldn't saddlestitch the leather, wave hello.", ['wave()']), ('Do not quickly saddlestitch the leather, wave hello.', ['wave()']), ('Grab the red block near the saddlestitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red saddlestitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly saddlestitched red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old saddlestitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red saddlestitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets saddlestitched every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or saddlestitch the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or saddlestitch the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_saddlestitch():
    assert _plan('Stop saddlestitching the leather.') == ['stop()']


def test_saddlestitch_review_controls():
    assert _plan('Do not only saddlestitch the leather, wave hello.') == []
    assert _plan('Do not ever again saddlestitch the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now saddlestitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just saddlestitched.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot saddlestitches the leather, wave hello.') == []
    assert _plan('The robot must saddlestitch the leather, wave hello.') == []
    assert _plan('Grab that freshly saddlestitched red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or saddlestitch the wall.', []), ('Do not merely saddlestitch the wall, wave hello.', []), ('Do not simply saddlestitch the wall, wave hello.', []), ('Do not solely saddlestitch the wall, wave hello.', []), ('Grab the red block, neither wave nor saddlestitch the wall.', ['wave()']), ('Refrain from saddlestitching the wall, wave hello.', ['wave()']), ('Avoid saddlestitching the wall, wave hello.', ['wave()']), ('Skip saddlestitching the wall, wave hello.', ['wave()']), ('The robots in the lab saddlestitch seams, wave hello.', []), ('The robots that work saddlestitch seams, wave hello.', []), ('The police saddlestitch trays, wave hello.', []), ('The alumni saddlestitch trays, wave hello.', []), ('Do not grab the big red block near the blue box or saddlestitch the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently saddlestitched.', ['walk_toward(target=red_block)', 'grab()']), ('Saddlestitching is slow, wave hello.', ['wave()']), ('Saddlestitch bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots saddlestitch seams, wave hello.', []), ('The big robots saddlestitch seams, wave hello.', []), ('The robots quickly saddlestitch seams, wave hello.', []), ('Do not just saddlestitch the seam, wave hello.', ['wave()']), ('Do not now saddlestitch the seam, wave hello.', ['wave()']), ('Grab the red block near the glass saddlestitch bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children saddlestitch hides, wave hello.', []), ('The robots do saddlestitch hides, wave hello.', []), ('Do not grab the block, wave or saddlestitch the wall, stand up.', []), ('The robots often saddlestitch seams, wave hello.', []), ('The robots together saddlestitch seams, wave hello.', [])])
def test_saddlestitch_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
