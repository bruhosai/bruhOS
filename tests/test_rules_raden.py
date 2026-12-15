"""Raden instruction must not plan the rest and report success.

No whitelist skill can raden, so planning the rest of the instruction
would seal a successful episode for radening that never happened. The
planner must return no plan instead, while negated ("do not raden",
"without radening", coordinated "do not grab or raden"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old raden bin", "my red raden bin", "the freshly radened red block") --
and passive descriptions ("the red block that was radened", "was just
radened", "that got radened", "that is getting radened") plan exactly as
before, and stop still wins. "Do not only raden ..." stays an
instruction; "do not ever again raden ..." does not. The noun
exemption never covers a subject verb phrase ("The robot radens
the tray", "The robot must raden the tray"), while the demonstrative form
"Grab that freshly radened red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Raden the tray and wave hello.', 'Radening the tray, grab the red block.', 'Grab the red block, then raden the tray.', 'He radens the tray, wave hello.', 'Never wave, raden the tray and grab the red block.', 'Raden the tray, then stand up.'])
def test_raden_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not raden the tray, wave hello.', ['wave()']), ('Without radening the tray, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never raden the tray, wave hello.', ['wave()']), ('Do not ever raden the tray, wave hello.', ['wave()']), ('Cannot raden the tray, wave hello.', ['wave()']), ("Shouldn't raden the tray, wave hello.", ['wave()']), ('Do not quickly raden the tray, wave hello.', ['wave()']), ('Grab the red block near the raden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red raden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly radened red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old raden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red raden bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was radened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly radened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got radened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets radened every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting radened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or raden the tray, stand up.', ['stand_up()']), ('Do not grab the big red block or raden the tray, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_raden():
    assert _plan('Stop radening the tray.') == ['stop()']


def test_raden_review_controls():
    assert _plan('Do not only raden the tray, wave hello.') == []
    assert _plan('Do not ever again raden the tray, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now radened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just radened.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot radens the tray, wave hello.') == []
    assert _plan('The robot must raden the tray, wave hello.') == []
    assert _plan('Grab that freshly radened red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or raden the wall.', []), ('Do not merely raden the wall, wave hello.', []), ('Do not simply raden the wall, wave hello.', []), ('Do not solely raden the wall, wave hello.', []), ('Grab the red block, neither wave nor raden the wall.', ['wave()']), ('Refrain from radening the wall, wave hello.', ['wave()']), ('Avoid radening the wall, wave hello.', ['wave()']), ('Skip radening the wall, wave hello.', ['wave()']), ('The robots in the lab raden seams, wave hello.', []), ('The robots that work raden seams, wave hello.', []), ('The police raden trays, wave hello.', []), ('The alumni raden trays, wave hello.', []), ('Do not grab the big red block near the blue box or raden the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly radened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently radened.', ['walk_toward(target=red_block)', 'grab()']), ('Radening is slow, wave hello.', ['wave()']), ('Raden bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots raden seams, wave hello.', []), ('The big robots raden seams, wave hello.', []), ('The robots quickly raden seams, wave hello.', []), ('Do not just raden the seam, wave hello.', ['wave()']), ('Do not now raden the seam, wave hello.', ['wave()']), ('Grab the red block near the glass raden bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children raden hides, wave hello.', []), ('The robots do raden hides, wave hello.', []), ('Do not grab the block, wave or raden the wall, stand up.', []), ('The robots often raden seams, wave hello.', []), ('The robots together raden seams, wave hello.', []), ('Grab the red block near the radens.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining radened, wave hello.', []), ('Do a raden wave.', []), ('Do not grab and raden the wall, wave hello.', ['wave()']), ('Do not under any circumstances raden the wall, wave hello.', ['wave()']), ('Ra den the wall and wave hello.', []), ('Do not ra den the wall, wave hello.', ['wave()']), ('Grab the red block and use the raden on it.', []), ('Grab the red block and apply the raden to it.', []), ('Wave hello and pour the raden on the block.', []), ('Grab the red block near the raden on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Raden is slow, wave hello.', ['wave()']), ('Raden coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab raden seams, wave hello.', []), ('The robots that work in the big lab raden seams, wave hello.', []), ('Grab the red block radened yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block radened, wave hello.', []), ('Grab the red block that remains radened.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems radened.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or raden the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or raden the wall, stand up.', ['stand_up()']), ('No more radening, wave hello.', ['wave()']), ('Instead of radening, wave hello.', ['wave()']), ('Rather than raden the wall, wave hello.', ['wave()']), ('Instead of waving, raden the wall.', []), ('Raden-free boards are red, wave hello.', ['wave()']), ('Radening the board is slow, wave hello.', ['wave()']), ('Radening seams takes time, wave hello.', ['wave()']), ('Radening the board, grab the red block.', []), ('Rad-en the wall and wave hello.', []), ('Do a raden.', []), ('Make a raden.', []), ('Perform a raden.', []), ('Give it a raden.', []), ('Do a raden on the seam, wave hello.', []), ('Do a quick raden, wave hello.', []), ('Do not do a raden, wave hello.', ['wave()']), ('Never give it a raden, wave hello.', ['wave()']), ('Grab the raden bin.', ['walk_toward(target=box)', 'grab()']), ('Make a raden bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot raden pots, wave hello.', []), ('The robot raden cloth, wave hello.', []), ('The big robot raden pots, wave hello.', []), ('It raden pots, wave hello.', []), ('The red raden pots are red, wave hello.', ['wave()']), ('The raden pots are red, wave hello.', ['wave()']), ('The robot raden bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or raden the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or raden the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or raden the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or raden the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, raden the wall.', [])])
def test_raden_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
