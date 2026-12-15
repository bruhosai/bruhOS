"""Sashiko instruction must not plan the rest and report success.

No whitelist skill can sashiko, so planning the rest of the instruction
would seal a successful episode for sashikoing that never happened. The
planner must return no plan instead, while negated ("do not sashiko",
"without sashikoing", coordinated "do not grab or sashiko"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sashiko bin", "my red sashiko bin", "the freshly sashikoed red block") --
and passive descriptions ("the red block that was sashikoed", "was just
sashikoed", "that got sashikoed", "that is getting sashikoed") plan exactly as
before, and stop still wins. "Do not only sashiko ..." stays an
instruction; "do not ever again sashiko ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sashikos
the cloth", "The robot must sashiko the cloth"), while the demonstrative form
"Grab that freshly sashikoed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sashiko the cloth and wave hello.', 'Sashikoing the cloth, grab the red block.', 'Grab the red block, then sashiko the cloth.', 'He sashikos the cloth, wave hello.', 'Never wave, sashiko the cloth and grab the red block.', 'Sashiko the cloth, then stand up.'])
def test_sashiko_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sashiko the cloth, wave hello.', ['wave()']), ('Without sashikoing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sashiko the cloth, wave hello.', ['wave()']), ('Do not ever sashiko the cloth, wave hello.', ['wave()']), ('Cannot sashiko the cloth, wave hello.', ['wave()']), ("Shouldn't sashiko the cloth, wave hello.", ['wave()']), ('Do not quickly sashiko the cloth, wave hello.', ['wave()']), ('Grab the red block near the sashiko bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sashiko bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sashikoed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sashiko bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sashiko bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sashikoed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sashiko the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or sashiko the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sashiko():
    assert _plan('Stop sashikoing the cloth.') == ['stop()']


def test_sashiko_review_controls():
    assert _plan('Do not only sashiko the cloth, wave hello.') == []
    assert _plan('Do not ever again sashiko the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sashikoed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sashikoed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sashikos the cloth, wave hello.') == []
    assert _plan('The robot must sashiko the cloth, wave hello.') == []
    assert _plan('Grab that freshly sashikoed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sashiko the wall.', []), ('Do not merely sashiko the wall, wave hello.', []), ('Do not simply sashiko the wall, wave hello.', []), ('Do not solely sashiko the wall, wave hello.', []), ('Grab the red block, neither wave nor sashiko the wall.', ['wave()']), ('Refrain from sashikoing the wall, wave hello.', ['wave()']), ('Avoid sashikoing the wall, wave hello.', ['wave()']), ('Skip sashikoing the wall, wave hello.', ['wave()']), ('The robots in the lab sashiko seams, wave hello.', []), ('The robots that work sashiko seams, wave hello.', []), ('The police sashiko trays, wave hello.', []), ('The alumni sashiko trays, wave hello.', []), ('Do not grab the big red block near the blue box or sashiko the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sashikoed.', ['walk_toward(target=red_block)', 'grab()']), ('Sashikoing is slow, wave hello.', ['wave()']), ('Sashiko bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sashiko seams, wave hello.', []), ('The big robots sashiko seams, wave hello.', []), ('The robots quickly sashiko seams, wave hello.', []), ('Do not just sashiko the seam, wave hello.', ['wave()']), ('Do not now sashiko the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sashiko bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sashiko hides, wave hello.', []), ('The robots do sashiko hides, wave hello.', []), ('Do not grab the block, wave or sashiko the wall, stand up.', []), ('The robots often sashiko seams, wave hello.', []), ('The robots together sashiko seams, wave hello.', [])])
def test_sashiko_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
