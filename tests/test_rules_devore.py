"""Devore instruction must not plan the rest and report success.

No whitelist skill can devore, so planning the rest of the instruction
would seal a successful episode for devoring that never happened. The
planner must return no plan instead, while negated ("do not devore",
"without devoring", coordinated "do not grab or devore"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old devore bin", "my red devore bin", "the freshly devored red block") --
and passive descriptions ("the red block that was devored", "was just
devored", "that got devored", "that is getting devored") plan exactly as
before, and stop still wins. "Do not only devore ..." stays an
instruction; "do not ever again devore ..." does not. The noun
exemption never covers a subject verb phrase ("The robot devores
the cloth", "The robot must devore the cloth"), while the demonstrative form
"Grab that freshly devored red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Devore the cloth and wave hello.', 'Devoring the cloth, grab the red block.', 'Grab the red block, then devore the cloth.', 'He devores the cloth, wave hello.', 'Never wave, devore the cloth and grab the red block.', 'Devore the cloth, then stand up.'])
def test_devore_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not devore the cloth, wave hello.', ['wave()']), ('Without devoring the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never devore the cloth, wave hello.', ['wave()']), ('Do not ever devore the cloth, wave hello.', ['wave()']), ('Cannot devore the cloth, wave hello.', ['wave()']), ("Shouldn't devore the cloth, wave hello.", ['wave()']), ('Do not quickly devore the cloth, wave hello.', ['wave()']), ('Grab the red block near the devore bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red devore bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly devored red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old devore bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red devore bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was devored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly devored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got devored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets devored every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting devored.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or devore the cloth, stand up.', ['stand_up()']), ('Do not grab the big red block or devore the cloth, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_devore():
    assert _plan('Stop devoring the cloth.') == ['stop()']


def test_devore_review_controls():
    assert _plan('Do not only devore the cloth, wave hello.') == []
    assert _plan('Do not ever again devore the cloth, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now devored.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just devored.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot devores the cloth, wave hello.') == []
    assert _plan('The robot must devore the cloth, wave hello.') == []
    assert _plan('Grab that freshly devored red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or devore the wall.', []), ('Do not merely devore the wall, wave hello.', []), ('Do not simply devore the wall, wave hello.', []), ('Do not solely devore the wall, wave hello.', []), ('Do not grab or devore the wall, wave hello.', ['wave()']), ('Do not grab the big red block or devore the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor devore the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from devoring the wall, wave hello.', ['wave()']), ('Avoid devoring the wall, wave hello.', ['wave()']), ('Skip devoring the wall, wave hello.', ['wave()']), ('The robots in the lab devore seams, wave hello.', []), ('The robots that work devore seams, wave hello.', []), ('The police devore trays, wave hello.', []), ('The alumni devore trays, wave hello.', []), ('Do not grab the big red block near the blue box or devore the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly devored.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently devored.', ['walk_toward(target=red_block)', 'grab()']), ('Devoring is slow, wave hello.', ['wave()']), ('Devore bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the devores.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining devored, wave hello.', []), ('Do a devore wave.', []), ('Do not grab and devore the wall, wave hello.', ['wave()']), ('Do not under any circumstances devore the wall, wave hello.', ['wave()']), ('De vore the wall and wave hello.', []), ('Do not de vore the wall, wave hello.', ['wave()']), ('The robots devore seams, wave hello.', []), ('The big robots devore seams, wave hello.', []), ('The robots quickly devore seams, wave hello.', []), ('Do not just devore the seam, wave hello.', ['wave()']), ('Do not now devore the seam, wave hello.', ['wave()']), ('Grab the red block near the glass devore bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children devore hides, wave hello.', []), ('The robots do devore hides, wave hello.', []), ('Do not grab the block, wave or devore the wall, stand up.', []), ('The robots often devore seams, wave hello.', []), ('The robots together devore seams, wave hello.', [])])
def test_devore_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
