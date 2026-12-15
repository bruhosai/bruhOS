"""Kasuri instruction must not plan the rest and report success.

No whitelist skill can kasuri, so planning the rest of the instruction
would seal a successful episode for kasuriing that never happened. The
planner must return no plan instead, while negated ("do not kasuri",
"without kasuriing", coordinated "do not grab or kasuri"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old kasuri bin", "my red kasuri bin", "the freshly kasuried red block") --
and passive descriptions ("the red block that was kasuried", "was just
kasuried", "that got kasuried", "that is getting kasuried") plan exactly as
before, and stop still wins. "Do not only kasuri ..." stays an
instruction; "do not ever again kasuri ..." does not. The noun
exemption never covers a subject verb phrase ("The robot kasuris
the cloth", "The robot must kasuri the cloth"), while the demonstrative form
"Grab that freshly kasuried red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Kasuri the cloth and wave hello.', 'Kasuriing the cloth, grab the red block.', 'Grab the red block, then kasuri the cloth.', 'He kasuris the cloth, wave hello.', 'Never wave, kasuri the cloth and grab the red block.', 'Kasuri the cloth, then stand up.'])
def test_kasuri_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not kasuri the cloth, wave hello.', ['wave()']), ('Without kasuriing the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never kasuri the cloth, wave hello.', ['wave()']), ('Do not ever kasuri the cloth, wave hello.', ['wave()']), ('Cannot kasuri the cloth, wave hello.', ['wave()']), ("Shouldn't kasuri the cloth, wave hello.", ['wave()']), ('Do not quickly kasuri the cloth, wave hello.', ['wave()']), ('Grab the red block near the kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly kasuried red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets kasuried every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or kasuri the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or kasuri the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_kasuri():
    assert _plan('Stop kasuriing the cloth.') == ['stop()']


def test_kasuri_review_controls():
    assert _plan('Do not only kasuri the cloth, wave hello.') == []
    assert _plan('Do not ever again kasuri the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now kasuried.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just kasuried.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot kasuris the cloth, wave hello.') == []
    assert _plan('The robot must kasuri the cloth, wave hello.') == []
    assert _plan('Grab that freshly kasuried red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kasuri the wall.', []), ('Do not merely kasuri the wall, wave hello.', []), ('Do not simply kasuri the wall, wave hello.', []), ('Do not solely kasuri the wall, wave hello.', []), ('Grab the red block, neither wave nor kasuri the wall.', ['wave()']), ('Refrain from kasuriing the wall, wave hello.', ['wave()']), ('Avoid kasuriing the wall, wave hello.', ['wave()']), ('Skip kasuriing the wall, wave hello.', ['wave()']), ('The robots in the lab kasuri seams, wave hello.', []), ('The robots that work kasuri seams, wave hello.', []), ('The police kasuri trays, wave hello.', []), ('The alumni kasuri trays, wave hello.', []), ('Do not grab the big red block near the blue box or kasuri the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Kasuriing is slow, wave hello.', ['wave()']), ('Kasuri bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots kasuri seams, wave hello.', []), ('The big robots kasuri seams, wave hello.', []), ('The robots quickly kasuri seams, wave hello.', []), ('Do not just kasuri the seam, wave hello.', ['wave()']), ('Do not now kasuri the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kasuri hides, wave hello.', []), ('The robots do kasuri hides, wave hello.', []), ('Do not grab the block, wave or kasuri the wall, stand up.', []), ('The robots often kasuri seams, wave hello.', []), ('The robots together kasuri seams, wave hello.', [])])
def test_kasuri_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or kasuri the wall.', []), ('Do not merely kasuri the wall, wave hello.', []), ('Do not simply kasuri the wall, wave hello.', []), ('Do not solely kasuri the wall, wave hello.', []), ('Do not grab or kasuri the wall, wave hello.', ['wave()']), ('Do not grab the big red block or kasuri the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor kasuri the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from kasuriing the wall, wave hello.', ['wave()']), ('Avoid kasuriing the wall, wave hello.', ['wave()']), ('Skip kasuriing the wall, wave hello.', ['wave()']), ('The robots in the lab kasuri seams, wave hello.', []), ('The robots that work kasuri seams, wave hello.', []), ('The police kasuri trays, wave hello.', []), ('The alumni kasuri trays, wave hello.', []), ('Do not grab the big red block near the blue box or kasuri the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Kasuriing is slow, wave hello.', ['wave()']), ('Kasuri bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the kasuris.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining kasuried, wave hello.', []), ('Do a kasuri wave.', []), ('Do not grab and kasuri the wall, wave hello.', ['wave()']), ('Do not under any circumstances kasuri the wall, wave hello.', ['wave()']), ('Ka suri the wall and wave hello.', []), ('Do not ka suri the wall, wave hello.', ['wave()']), ('Grab the red block and use the kasuri on it.', []), ('Grab the red block and apply the kasuri to it.', []), ('Wave hello and pour the kasuri on the block.', []), ('Grab the red block near the kasuri on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Kasuri is slow, wave hello.', ['wave()']), ('Kasuri coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab kasuri seams, wave hello.', []), ('The robots that work in the big lab kasuri seams, wave hello.', []), ('Grab the red block kasuried yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block kasuried, wave hello.', []), ('Grab the red block that remains kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems kasuried.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or kasuri the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or kasuri the wall, stand up.', ['stand_up()']), ('No more kasuriing, wave hello.', ['wave()']), ('Instead of kasuriing, wave hello.', ['wave()']), ('Rather than kasuri the wall, wave hello.', ['wave()']), ('Instead of waving, kasuri the wall.', []), ('Kasuri-free boards are red, wave hello.', ['wave()']), ('Do a kasuri.', []), ('Make a kasuri.', []), ('Perform a kasuri.', []), ('Give it a kasuri.', []), ('Do a kasuri on the seam, wave hello.', []), ('Do not do a kasuri, wave hello.', ['wave()']), ('The robot kasuri pots, wave hello.', []), ('The red kasuri pots are red, wave hello.', ['wave()']), ('Do not grab or wave hello or kasuri the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or kasuri the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or kasuri the wall, stand up.', ['stand_up()']), ('Kasuriing the board is slow, wave hello.', ['wave()']), ('Kasuriing seams takes time, wave hello.', ['wave()']), ('Kasuriing the board, grab the red block.', []), ('Kas-uri the wall and wave hello.', []), ('Grab the red block kasuried yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block kasuried, wave hello.', []), ('The robots kasuri seams, wave hello.', []), ('The big robots kasuri seams, wave hello.', []), ('The robots quickly kasuri seams, wave hello.', []), ('Do not just kasuri the seam, wave hello.', ['wave()']), ('Do not now kasuri the seam, wave hello.', ['wave()']), ('Grab the red block near the glass kasuri bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children kasuri hides, wave hello.', []), ('The robots do kasuri hides, wave hello.', []), ('Do not grab the block, wave or kasuri the wall, stand up.', []), ('The robots often kasuri seams, wave hello.', []), ('The robots together kasuri seams, wave hello.', [])])
def test_kasuri_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
