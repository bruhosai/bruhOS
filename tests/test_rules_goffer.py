"""Goffer instruction must not plan the rest and report success.

No whitelist skill can goffer, so planning the rest of the instruction
would seal a successful episode for goffering that never happened. The
planner must return no plan instead, while negated ("do not goffer",
"without goffering", coordinated "do not grab or goffer"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old goffer bin", "my red goffer bin", "the freshly goffered red block") --
and passive descriptions ("the red block that was goffered", "was just
goffered", "that got goffered", "that is getting goffered") plan exactly as
before, and stop still wins. "Do not only goffer ..." stays an
instruction; "do not ever again goffer ..." does not. The noun
exemption never covers a subject verb phrase ("The robot goffers
the cloth", "The robot must goffer the cloth"), while the demonstrative form
"Grab that freshly goffered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Goffer the cloth and wave hello.', 'Goffering the cloth, grab the red block.', 'Grab the red block, then goffer the cloth.', 'He goffers the cloth, wave hello.', 'Never wave, goffer the cloth and grab the red block.', 'Goffer the cloth, then stand up.'])
def test_goffer_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not goffer the cloth, wave hello.', ['wave()']), ('Without goffering the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never goffer the cloth, wave hello.', ['wave()']), ('Do not ever goffer the cloth, wave hello.', ['wave()']), ('Cannot goffer the cloth, wave hello.', ['wave()']), ("Shouldn't goffer the cloth, wave hello.", ['wave()']), ('Do not quickly goffer the cloth, wave hello.', ['wave()']), ('Grab the red block near the goffer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red goffer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly goffered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old goffer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red goffer bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets goffered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or goffer the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or goffer the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_goffer():
    assert _plan('Stop goffering the cloth.') == ['stop()']


def test_goffer_review_controls():
    assert _plan('Do not only goffer the cloth, wave hello.') == []
    assert _plan('Do not ever again goffer the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now goffered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just goffered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot goffers the cloth, wave hello.') == []
    assert _plan('The robot must goffer the cloth, wave hello.') == []
    assert _plan('Grab that freshly goffered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or goffer the wall.', []), ('Do not merely goffer the wall, wave hello.', []), ('Do not simply goffer the wall, wave hello.', []), ('Do not solely goffer the wall, wave hello.', []), ('Do not grab or goffer the wall, wave hello.', ['wave()']), ('Do not grab the big red block or goffer the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor goffer the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from goffering the wall, wave hello.', ['wave()']), ('Avoid goffering the wall, wave hello.', ['wave()']), ('Skip goffering the wall, wave hello.', ['wave()']), ('The robots in the lab goffer seams, wave hello.', []), ('The robots that work goffer seams, wave hello.', []), ('The police goffer trays, wave hello.', []), ('The alumni goffer trays, wave hello.', []), ('Do not grab the big red block near the blue box or goffer the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently goffered.', ['walk_toward(target=red_block)', 'grab()']), ('Goffering is slow, wave hello.', ['wave()']), ('Goffer bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the goffers.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining goffered, wave hello.', []), ('Do a goffer wave.', []), ('Do not grab and goffer the wall, wave hello.', ['wave()']), ('Do not under any circumstances goffer the wall, wave hello.', ['wave()']), ('Go ffer the wall and wave hello.', []), ('Do not go ffer the wall, wave hello.', ['wave()']), ('The robots goffer seams, wave hello.', []), ('The big robots goffer seams, wave hello.', []), ('The robots quickly goffer seams, wave hello.', []), ('Do not just goffer the seam, wave hello.', ['wave()']), ('Do not now goffer the seam, wave hello.', ['wave()']), ('Grab the red block near the glass goffer bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children goffer hides, wave hello.', []), ('The robots do goffer hides, wave hello.', []), ('Do not grab the block, wave or goffer the wall, stand up.', []), ('The robots often goffer seams, wave hello.', []), ('The robots together goffer seams, wave hello.', [])])
def test_goffer_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
