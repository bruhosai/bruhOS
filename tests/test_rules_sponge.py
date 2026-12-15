"""Sponge instruction must not plan the rest and report success.

No whitelist skill can sponge, so planning the rest of the instruction
would seal a successful episode for sponging that never happened. The
planner must return no plan instead, while negated ("do not sponge",
"without sponging", coordinated "do not grab or sponge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sponge bin", "my red sponge bin", "the freshly sponged red block") --
and passive descriptions ("the red block that was sponged", "was just
sponged", "that got sponged", "that is getting sponged") plan exactly as
before, and stop still wins. "Do not only sponge ..." stays an
instruction; "do not ever again sponge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sponges
the cloth", "The robot must sponge the cloth"), while the demonstrative form
"Grab that freshly sponged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sponge the cloth and wave hello.', 'Sponging the cloth, grab the red block.', 'Grab the red block, then sponge the cloth.', 'He sponges the cloth, wave hello.', 'Never wave, sponge the cloth and grab the red block.', 'Sponge the cloth, then stand up.'])
def test_sponge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sponge the cloth, wave hello.', ['wave()']), ('Without sponging the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sponge the cloth, wave hello.', ['wave()']), ('Do not ever sponge the cloth, wave hello.', ['wave()']), ('Cannot sponge the cloth, wave hello.', ['wave()']), ("Shouldn't sponge the cloth, wave hello.", ['wave()']), ('Do not quickly sponge the cloth, wave hello.', ['wave()']), ('Grab the red block near the sponge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sponge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sponged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sponge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sponge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sponged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sponge the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or sponge the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sponge():
    assert _plan('Stop sponging the cloth.') == ['stop()']


def test_sponge_review_controls():
    assert _plan('Do not only sponge the cloth, wave hello.') == []
    assert _plan('Do not ever again sponge the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sponged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sponged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sponges the cloth, wave hello.') == []
    assert _plan('The robot must sponge the cloth, wave hello.') == []
    assert _plan('Grab that freshly sponged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sponge the wall.', []), ('Do not merely sponge the wall, wave hello.', []), ('Do not simply sponge the wall, wave hello.', []), ('Do not solely sponge the wall, wave hello.', []), ('Do not grab or sponge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sponge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor sponge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from sponging the wall, wave hello.', ['wave()']), ('Avoid sponging the wall, wave hello.', ['wave()']), ('Skip sponging the wall, wave hello.', ['wave()']), ('The robots in the lab sponge seams, wave hello.', []), ('The robots that work sponge seams, wave hello.', []), ('The police sponge trays, wave hello.', []), ('The alumni sponge trays, wave hello.', []), ('Do not grab the big red block near the blue box or sponge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sponged.', ['walk_toward(target=red_block)', 'grab()']), ('Sponging is slow, wave hello.', ['wave()']), ('Sponge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the sponges.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sponged, wave hello.', []), ('Do a sponge wave.', []), ('Do not grab and sponge the wall, wave hello.', ['wave()']), ('Do not under any circumstances sponge the wall, wave hello.', ['wave()']), ('Sp onge the wall and wave hello.', []), ('Do not sp onge the wall, wave hello.', ['wave()']), ('The robots sponge seams, wave hello.', []), ('The big robots sponge seams, wave hello.', []), ('The robots quickly sponge seams, wave hello.', []), ('Do not just sponge the seam, wave hello.', ['wave()']), ('Do not now sponge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sponge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sponge hides, wave hello.', []), ('The robots do sponge hides, wave hello.', []), ('Do not grab the block, wave or sponge the wall, stand up.', []), ('The robots often sponge seams, wave hello.', []), ('The robots together sponge seams, wave hello.', [])])
def test_sponge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
