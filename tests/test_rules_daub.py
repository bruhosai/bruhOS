"""Daub instruction must not plan the rest and report success.

No whitelist skill can daub, so planning the rest of the instruction
would seal a successful episode for daubing that never happened. The
planner must return no plan instead, while negated ("do not daub",
"without daubing", coordinated "do not grab or daub"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old daub bin", "my red daub bin", "the freshly daubed red block") --
and passive descriptions ("the red block that was daubed", "was just
daubed", "that got daubed", "that is getting daubed") plan exactly as
before, and stop still wins. "Do not only daub ..." stays an
instruction; "do not ever again daub ..." does not. The noun
exemption never covers a subject verb phrase ("The robot daubs
the wall", "The robot must daub the wall"), while the demonstrative form
"Grab that freshly daubed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Daub the wall and wave hello.', 'Daubing the wall, grab the red block.', 'Grab the red block, then daub the wall.', 'He daubs the wall, wave hello.', 'Never wave, daub the wall and grab the red block.', 'Daub the wall, then stand up.'])
def test_daub_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not daub the wall, wave hello.', ['wave()']), ('Without daubing the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never daub the wall, wave hello.', ['wave()']), ('Do not ever daub the wall, wave hello.', ['wave()']), ('Cannot daub the wall, wave hello.', ['wave()']), ("Shouldn't daub the wall, wave hello.", ['wave()']), ('Do not quickly daub the wall, wave hello.', ['wave()']), ('Grab the red block near the daub bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red daub bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly daubed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old daub bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red daub bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets daubed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or daub the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or daub the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_daub():
    assert _plan('Stop daubing the wall.') == ['stop()']


def test_daub_review_controls():
    assert _plan('Do not only daub the wall, wave hello.') == []
    assert _plan('Do not ever again daub the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now daubed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just daubed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot daubs the wall, wave hello.') == []
    assert _plan('The robot must daub the wall, wave hello.') == []
    assert _plan('Grab that freshly daubed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or daub the wall.', []), ('Do not merely daub the wall, wave hello.', []), ('Do not simply daub the wall, wave hello.', []), ('Do not solely daub the wall, wave hello.', []), ('Grab the red block, neither wave nor daub the wall.', ['wave()']), ('Refrain from daubing the wall, wave hello.', ['wave()']), ('Avoid daubing the wall, wave hello.', ['wave()']), ('Skip daubing the wall, wave hello.', ['wave()']), ('The robots in the lab daub seams, wave hello.', []), ('The robots that work daub seams, wave hello.', []), ('The police daub trays, wave hello.', []), ('The alumni daub trays, wave hello.', []), ('Do not grab the big red block near the blue box or daub the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Daubing is slow, wave hello.', ['wave()']), ('Daub bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots daub seams, wave hello.', []), ('The big robots daub seams, wave hello.', []), ('The robots quickly daub seams, wave hello.', []), ('Do not just daub the seam, wave hello.', ['wave()']), ('Do not now daub the seam, wave hello.', ['wave()']), ('Grab the red block near the glass daub bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children daub hides, wave hello.', []), ('The robots do daub hides, wave hello.', []), ('Do not grab the block, wave or daub the wall, stand up.', []), ('The robots often daub seams, wave hello.', []), ('The robots together daub seams, wave hello.', []), ('Grab the red block near the daubs.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining daubed, wave hello.', []), ('Do a daub wave.', []), ('Do not grab and daub the wall, wave hello.', ['wave()']), ('Do not under any circumstances daub the wall, wave hello.', ['wave()']), ('Da ub the wall and wave hello.', []), ('Do not da ub the wall, wave hello.', ['wave()']), ('Grab the red block and use the daub on it.', []), ('Grab the red block and apply the daub to it.', []), ('Wave hello and pour the daub on the block.', []), ('Grab the red block near the daub on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Daub is slow, wave hello.', ['wave()']), ('Daub coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab daub seams, wave hello.', []), ('The robots that work in the big lab daub seams, wave hello.', []), ('Grab the red block daubed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block daubed, wave hello.', []), ('Grab the red block that remains daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems daubed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or daub the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or daub the wall, stand up.', ['stand_up()']), ('No more daubing, wave hello.', ['wave()']), ('Instead of daubing, wave hello.', ['wave()']), ('Rather than daub the wall, wave hello.', ['wave()']), ('Instead of waving, daub the wall.', []), ('Daub-free boards are red, wave hello.', ['wave()']), ('Daubing the board is slow, wave hello.', ['wave()']), ('Daubing seams takes time, wave hello.', ['wave()']), ('Daubing the board, grab the red block.', []), ('Dau-b the wall and wave hello.', [])])
def test_daub_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
