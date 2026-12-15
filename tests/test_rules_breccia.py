"""Breccia instruction must not plan the rest and report success.

No whitelist skill can breccia, so planning the rest of the instruction
would seal a successful episode for brecciaing that never happened. The
planner must return no plan instead, while negated ("do not breccia",
"without brecciaing", coordinated "do not grab or breccia"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old breccia bin", "my red breccia bin", "the freshly brecciaed red block") --
and passive descriptions ("the red block that was brecciaed", "was just
brecciaed", "that got brecciaed", "that is getting brecciaed") plan exactly as
before, and stop still wins. "Do not only breccia ..." stays an
instruction; "do not ever again breccia ..." does not. The noun
exemption never covers a subject verb phrase ("The robot breccias
the slab", "The robot must breccia the slab"), while the demonstrative form
"Grab that freshly brecciaed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Breccia the slab and wave hello.', 'Brecciaing the slab, grab the red block.', 'Grab the red block, then breccia the slab.', 'He breccias the slab, wave hello.', 'Never wave, breccia the slab and grab the red block.', 'Breccia the slab, then stand up.'])
def test_breccia_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not breccia the slab, wave hello.', ['wave()']), ('Without brecciaing the slab, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never breccia the slab, wave hello.', ['wave()']), ('Do not ever breccia the slab, wave hello.', ['wave()']), ('Cannot breccia the slab, wave hello.', ['wave()']), ("Shouldn't breccia the slab, wave hello.", ['wave()']), ('Do not quickly breccia the slab, wave hello.', ['wave()']), ('Grab the red block near the breccia bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red breccia bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly brecciaed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old breccia bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red breccia bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets brecciaed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or breccia the slab, stand up.', ['stand_up()']), ('Do not grab the big red block or breccia the slab, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_breccia():
    assert _plan('Stop brecciaing the slab.') == ['stop()']


def test_breccia_review_controls():
    assert _plan('Do not only breccia the slab, wave hello.') == []
    assert _plan('Do not ever again breccia the slab, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now brecciaed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just brecciaed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot breccias the slab, wave hello.') == []
    assert _plan('The robot must breccia the slab, wave hello.') == []
    assert _plan('Grab that freshly brecciaed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or breccia the wall.', []), ('Do not merely breccia the wall, wave hello.', []), ('Do not simply breccia the wall, wave hello.', []), ('Do not solely breccia the wall, wave hello.', []), ('Grab the red block, neither wave nor breccia the wall.', ['wave()']), ('Refrain from brecciaing the wall, wave hello.', ['wave()']), ('Avoid brecciaing the wall, wave hello.', ['wave()']), ('Skip brecciaing the wall, wave hello.', ['wave()']), ('The robots in the lab breccia seams, wave hello.', []), ('The robots that work breccia seams, wave hello.', []), ('The police breccia trays, wave hello.', []), ('The alumni breccia trays, wave hello.', []), ('Do not grab the big red block near the blue box or breccia the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Brecciaing is slow, wave hello.', ['wave()']), ('Breccia bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots breccia seams, wave hello.', []), ('The big robots breccia seams, wave hello.', []), ('The robots quickly breccia seams, wave hello.', []), ('Do not just breccia the seam, wave hello.', ['wave()']), ('Do not now breccia the seam, wave hello.', ['wave()']), ('Grab the red block near the glass breccia bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children breccia hides, wave hello.', []), ('The robots do breccia hides, wave hello.', []), ('Do not grab the block, wave or breccia the wall, stand up.', []), ('The robots often breccia seams, wave hello.', []), ('The robots together breccia seams, wave hello.', []), ('Grab the red block near the breccias.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining brecciaed, wave hello.', []), ('Do a breccia wave.', []), ('Do not grab and breccia the wall, wave hello.', ['wave()']), ('Do not under any circumstances breccia the wall, wave hello.', ['wave()']), ('Br eccia the wall and wave hello.', []), ('Do not br eccia the wall, wave hello.', ['wave()']), ('Grab the red block and use the breccia on it.', []), ('Grab the red block and apply the breccia to it.', []), ('Wave hello and pour the breccia on the block.', []), ('Grab the red block near the breccia on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Breccia is slow, wave hello.', ['wave()']), ('Breccia coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab breccia seams, wave hello.', []), ('The robots that work in the big lab breccia seams, wave hello.', []), ('Grab the red block brecciaed yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block brecciaed, wave hello.', []), ('Grab the red block that remains brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems brecciaed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or breccia the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or breccia the wall, stand up.', ['stand_up()']), ('No more brecciaing, wave hello.', ['wave()']), ('Instead of brecciaing, wave hello.', ['wave()']), ('Rather than breccia the wall, wave hello.', ['wave()']), ('Instead of waving, breccia the wall.', []), ('Breccia-free boards are red, wave hello.', ['wave()']), ('Brecciaing the board is slow, wave hello.', ['wave()']), ('Brecciaing seams takes time, wave hello.', ['wave()']), ('Brecciaing the board, grab the red block.', []), ('Bre-ccia the wall and wave hello.', []), ('Do a breccia.', []), ('Make a breccia.', []), ('Perform a breccia.', []), ('Give it a breccia.', []), ('Do a breccia on the seam, wave hello.', []), ('Do a quick breccia, wave hello.', []), ('Do not do a breccia, wave hello.', ['wave()']), ('Never give it a breccia, wave hello.', ['wave()']), ('Grab the breccia bin.', ['walk_toward(target=box)', 'grab()']), ('Make a breccia bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot breccia pots, wave hello.', []), ('The robot breccia cloth, wave hello.', []), ('The big robot breccia pots, wave hello.', []), ('It breccia pots, wave hello.', []), ('The red breccia pots are red, wave hello.', ['wave()']), ('The breccia pots are red, wave hello.', ['wave()']), ('The robot breccia bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or breccia the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or breccia the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or breccia the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or breccia the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, breccia the wall.', [])])
def test_breccia_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
