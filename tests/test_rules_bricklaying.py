"""Bricklaying instruction must not plan the rest and report success.

No whitelist skill can bricklaying, so planning the rest of the instruction
would seal a successful episode for bricklayinging that never happened. The
planner must return no plan instead, while negated ("do not bricklaying",
"without bricklayinging", coordinated "do not grab or bricklaying"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bricklaying bin", "my red bricklaying bin", "the freshly bricklayinged red block") --
and passive descriptions ("the red block that was bricklayinged", "was just
bricklayinged", "that got bricklayinged", "that is getting bricklayinged") plan exactly as
before, and stop still wins. "Do not only bricklaying ..." stays an
instruction; "do not ever again bricklaying ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bricklayings
the wall", "The robot must bricklaying the wall"), while the demonstrative form
"Grab that freshly bricklayinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bricklaying the wall and wave hello.', 'Bricklayinging the wall, grab the red block.', 'Grab the red block, then bricklaying the wall.', 'He bricklayings the wall, wave hello.', 'Never wave, bricklaying the wall and grab the red block.', 'Bricklaying the wall, then stand up.'])
def test_bricklaying_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bricklaying the wall, wave hello.', ['wave()']), ('Without bricklayinging the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bricklaying the wall, wave hello.', ['wave()']), ('Do not ever bricklaying the wall, wave hello.', ['wave()']), ('Cannot bricklaying the wall, wave hello.', ['wave()']), ("Shouldn't bricklaying the wall, wave hello.", ['wave()']), ('Do not quickly bricklaying the wall, wave hello.', ['wave()']), ('Grab the red block near the bricklaying bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bricklaying bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bricklayinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bricklaying bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bricklaying bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bricklayinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or bricklaying the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bricklaying():
    assert _plan('Stop bricklayinging the wall.') == ['stop()']


def test_bricklaying_review_controls():
    assert _plan('Do not only bricklaying the wall, wave hello.') == []
    assert _plan('Do not ever again bricklaying the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bricklayinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bricklayinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bricklayings the wall, wave hello.') == []
    assert _plan('The robot must bricklaying the wall, wave hello.') == []
    assert _plan('Grab that freshly bricklayinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bricklaying the wall.', []), ('Do not merely bricklaying the wall, wave hello.', []), ('Do not simply bricklaying the wall, wave hello.', []), ('Do not solely bricklaying the wall, wave hello.', []), ('Grab the red block, neither wave nor bricklaying the wall.', ['wave()']), ('Refrain from bricklayinging the wall, wave hello.', ['wave()']), ('Avoid bricklayinging the wall, wave hello.', ['wave()']), ('Skip bricklayinging the wall, wave hello.', ['wave()']), ('The robots in the lab bricklaying seams, wave hello.', []), ('The robots that work bricklaying seams, wave hello.', []), ('The police bricklaying trays, wave hello.', []), ('The alumni bricklaying trays, wave hello.', []), ('Do not grab the big red block near the blue box or bricklaying the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Bricklayinging is slow, wave hello.', ['wave()']), ('Bricklaying bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bricklaying seams, wave hello.', []), ('The big robots bricklaying seams, wave hello.', []), ('The robots quickly bricklaying seams, wave hello.', []), ('Do not just bricklaying the seam, wave hello.', ['wave()']), ('Do not now bricklaying the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bricklaying bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bricklaying hides, wave hello.', []), ('The robots do bricklaying hides, wave hello.', []), ('Do not grab the block, wave or bricklaying the wall, stand up.', []), ('The robots often bricklaying seams, wave hello.', []), ('The robots together bricklaying seams, wave hello.', []), ('Grab the red block near the bricklayings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bricklayinged, wave hello.', []), ('Do a bricklaying wave.', []), ('Do not grab and bricklaying the wall, wave hello.', ['wave()']), ('Do not under any circumstances bricklaying the wall, wave hello.', ['wave()']), ('Br icklaying the wall and wave hello.', []), ('Do not br icklaying the wall, wave hello.', ['wave()']), ('Grab the red block and use the bricklaying on it.', []), ('Grab the red block and apply the bricklaying to it.', []), ('Wave hello and pour the bricklaying on the block.', []), ('Grab the red block near the bricklaying on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bricklaying is slow, wave hello.', ['wave()']), ('Bricklaying coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bricklaying seams, wave hello.', []), ('The robots that work in the big lab bricklaying seams, wave hello.', []), ('Grab the red block bricklayinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bricklayinged, wave hello.', []), ('Grab the red block that remains bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bricklayinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bricklaying the wall, stand up.', ['stand_up()']), ('No more bricklayinging, wave hello.', ['wave()']), ('Instead of bricklayinging, wave hello.', ['wave()']), ('Rather than bricklaying the wall, wave hello.', ['wave()']), ('Instead of waving, bricklaying the wall.', []), ('Bricklaying-free boards are red, wave hello.', ['wave()']), ('Bricklayinging the board is slow, wave hello.', ['wave()']), ('Bricklayinging seams takes time, wave hello.', ['wave()']), ('Bricklayinging the board, grab the red block.', []), ('Bri-cklaying the wall and wave hello.', []), ('Do a bricklaying.', []), ('Make a bricklaying.', []), ('Perform a bricklaying.', []), ('Give it a bricklaying.', []), ('Do a bricklaying on the seam, wave hello.', []), ('Do a quick bricklaying, wave hello.', []), ('Do not do a bricklaying, wave hello.', ['wave()']), ('Never give it a bricklaying, wave hello.', ['wave()']), ('Grab the bricklaying bin.', ['walk_toward(target=box)', 'grab()']), ('Make a bricklaying bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot bricklaying pots, wave hello.', []), ('The robot bricklaying cloth, wave hello.', []), ('The big robot bricklaying pots, wave hello.', []), ('It bricklaying pots, wave hello.', []), ('The red bricklaying pots are red, wave hello.', ['wave()']), ('The bricklaying pots are red, wave hello.', ['wave()']), ('The robot bricklaying bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or bricklaying the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, bricklaying the wall.', [])])
def test_bricklaying_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
