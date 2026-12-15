"""Beadblast instruction must not plan the rest and report success.

No whitelist skill can beadblast, so planning the rest of the instruction
would seal a successful episode for beadblasting that never happened. The
planner must return no plan instead, while negated ("do not beadblast",
"without beadblasting", coordinated "do not grab or beadblast"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old beadblast bin", "my red beadblast bin", "the freshly beadblasted red block") --
and passive descriptions ("the red block that was beadblasted", "was just
beadblasted", "that got beadblasted", "that is getting beadblasted") plan exactly as
before, and stop still wins. "Do not only beadblast ..." stays an
instruction; "do not ever again beadblast ..." does not. The noun
exemption never covers a subject verb phrase ("The robot beadblasts
the steel", "The robot must beadblast the steel"), while the demonstrative form
"Grab that freshly beadblasted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Beadblast the steel and wave hello.', 'Beadblasting the steel, grab the red block.', 'Grab the red block, then beadblast the steel.', 'He beadblasts the steel, wave hello.', 'Never wave, beadblast the steel and grab the red block.', 'Beadblast the steel, then stand up.'])
def test_beadblast_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not beadblast the steel, wave hello.', ['wave()']), ('Without beadblasting the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never beadblast the steel, wave hello.', ['wave()']), ('Do not ever beadblast the steel, wave hello.', ['wave()']), ('Cannot beadblast the steel, wave hello.', ['wave()']), ("Shouldn't beadblast the steel, wave hello.", ['wave()']), ('Do not quickly beadblast the steel, wave hello.', ['wave()']), ('Grab the red block near the beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly beadblasted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets beadblasted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or beadblast the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or beadblast the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_beadblast():
    assert _plan('Stop beadblasting the steel.') == ['stop()']


def test_beadblast_review_controls():
    assert _plan('Do not only beadblast the steel, wave hello.') == []
    assert _plan('Do not ever again beadblast the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now beadblasted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just beadblasted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot beadblasts the steel, wave hello.') == []
    assert _plan('The robot must beadblast the steel, wave hello.') == []
    assert _plan('Grab that freshly beadblasted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or beadblast the wall.', []), ('Do not merely beadblast the wall, wave hello.', []), ('Do not simply beadblast the wall, wave hello.', []), ('Do not solely beadblast the wall, wave hello.', []), ('Grab the red block, neither wave nor beadblast the wall.', ['wave()']), ('Refrain from beadblasting the wall, wave hello.', ['wave()']), ('Avoid beadblasting the wall, wave hello.', ['wave()']), ('Skip beadblasting the wall, wave hello.', ['wave()']), ('The robots in the lab beadblast seams, wave hello.', []), ('The robots that work beadblast seams, wave hello.', []), ('The police beadblast trays, wave hello.', []), ('The alumni beadblast trays, wave hello.', []), ('Do not grab the big red block near the blue box or beadblast the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Beadblasting is slow, wave hello.', ['wave()']), ('Beadblast bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots beadblast seams, wave hello.', []), ('The big robots beadblast seams, wave hello.', []), ('The robots quickly beadblast seams, wave hello.', []), ('Do not just beadblast the seam, wave hello.', ['wave()']), ('Do not now beadblast the seam, wave hello.', ['wave()']), ('Grab the red block near the glass beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children beadblast hides, wave hello.', []), ('The robots do beadblast hides, wave hello.', []), ('Do not grab the block, wave or beadblast the wall, stand up.', []), ('The robots often beadblast seams, wave hello.', []), ('The robots together beadblast seams, wave hello.', [])])
def test_beadblast_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or beadblast the wall.', []), ('Do not merely beadblast the wall, wave hello.', []), ('Do not simply beadblast the wall, wave hello.', []), ('Do not solely beadblast the wall, wave hello.', []), ('Do not grab or beadblast the wall, wave hello.', ['wave()']), ('Do not grab the big red block or beadblast the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor beadblast the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from beadblasting the wall, wave hello.', ['wave()']), ('Avoid beadblasting the wall, wave hello.', ['wave()']), ('Skip beadblasting the wall, wave hello.', ['wave()']), ('The robots in the lab beadblast seams, wave hello.', []), ('The robots that work beadblast seams, wave hello.', []), ('The police beadblast trays, wave hello.', []), ('The alumni beadblast trays, wave hello.', []), ('Do not grab the big red block near the blue box or beadblast the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Beadblasting is slow, wave hello.', ['wave()']), ('Beadblast bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the beadblasts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining beadblasted, wave hello.', []), ('Do a beadblast wave.', []), ('Do not grab and beadblast the wall, wave hello.', ['wave()']), ('Do not under any circumstances beadblast the wall, wave hello.', ['wave()']), ('Be adblast the wall and wave hello.', []), ('Do not be adblast the wall, wave hello.', ['wave()']), ('Grab the red block and use the beadblast on it.', []), ('Grab the red block and apply the beadblast to it.', []), ('Wave hello and pour the beadblast on the block.', []), ('Grab the red block near the beadblast on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Beadblast is slow, wave hello.', ['wave()']), ('Beadblast coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab beadblast seams, wave hello.', []), ('The robots that work in the big lab beadblast seams, wave hello.', []), ('Grab the red block beadblasted yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block beadblasted, wave hello.', []), ('Grab the red block that remains beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems beadblasted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or beadblast the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or beadblast the wall, stand up.', ['stand_up()']), ('No more beadblasting, wave hello.', ['wave()']), ('Instead of beadblasting, wave hello.', ['wave()']), ('Rather than beadblast the wall, wave hello.', ['wave()']), ('Instead of waving, beadblast the wall.', []), ('Beadblast-free boards are red, wave hello.', ['wave()']), ('The robots beadblast seams, wave hello.', []), ('The big robots beadblast seams, wave hello.', []), ('The robots quickly beadblast seams, wave hello.', []), ('Do not just beadblast the seam, wave hello.', ['wave()']), ('Do not now beadblast the seam, wave hello.', ['wave()']), ('Grab the red block near the glass beadblast bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children beadblast hides, wave hello.', []), ('The robots do beadblast hides, wave hello.', []), ('Do not grab the block, wave or beadblast the wall, stand up.', []), ('The robots often beadblast seams, wave hello.', []), ('The robots together beadblast seams, wave hello.', [])])
def test_beadblast_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
