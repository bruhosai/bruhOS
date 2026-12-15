"""Pebble instruction must not plan the rest and report success.

No whitelist skill can pebble, so planning the rest of the instruction
would seal a successful episode for pebbling that never happened. The
planner must return no plan instead, while negated ("do not pebble",
"without pebbling", coordinated "do not grab or pebble"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pebble bin", "my red pebble bin", "the freshly pebbled red block") --
and passive descriptions ("the red block that was pebbled", "was just
pebbled", "that got pebbled", "that is getting pebbled") plan exactly as
before, and stop still wins. "Do not only pebble ..." stays an
instruction; "do not ever again pebble ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pebbles
the leather", "The robot must pebble the leather"), while the demonstrative form
"Grab that freshly pebbled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pebble the leather and wave hello.', 'Pebbling the leather, grab the red block.', 'Grab the red block, then pebble the leather.', 'He pebbles the leather, wave hello.', 'Never wave, pebble the leather and grab the red block.', 'Pebble the leather, then stand up.'])
def test_pebble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pebble the leather, wave hello.', ['wave()']), ('Without pebbling the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pebble the leather, wave hello.', ['wave()']), ('Do not ever pebble the leather, wave hello.', ['wave()']), ('Cannot pebble the leather, wave hello.', ['wave()']), ("Shouldn't pebble the leather, wave hello.", ['wave()']), ('Do not quickly pebble the leather, wave hello.', ['wave()']), ('Grab the red block near the pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pebbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pebbled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pebble the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or pebble the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pebble():
    assert _plan('Stop pebbling the leather.') == ['stop()']


def test_pebble_review_controls():
    assert _plan('Do not only pebble the leather, wave hello.') == []
    assert _plan('Do not ever again pebble the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pebbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pebbled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pebbles the leather, wave hello.') == []
    assert _plan('The robot must pebble the leather, wave hello.') == []
    assert _plan('Grab that freshly pebbled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pebble the wall.', []), ('Do not merely pebble the wall, wave hello.', []), ('Do not simply pebble the wall, wave hello.', []), ('Do not solely pebble the wall, wave hello.', []), ('Do not grab or pebble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pebble the wall, wave hello.', ['wave()']), ('The robots pebble seams, wave hello.', []), ('The big robots pebble seams, wave hello.', []), ('The robots quickly pebble seams, wave hello.', []), ('Do not just pebble the seam, wave hello.', ['wave()']), ('Do not now pebble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pebble hides, wave hello.', []), ('The robots do pebble hides, wave hello.', []), ('Do not grab the block, wave or pebble the wall, stand up.', [])])
def test_pebble_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pebble the wall.', []), ('Do not merely pebble the wall, wave hello.', []), ('Do not simply pebble the wall, wave hello.', []), ('Do not solely pebble the wall, wave hello.', []), ('Do not grab or pebble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pebble the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor pebble the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from pebbling the wall, wave hello.', ['wave()']), ('Avoid pebbling the wall, wave hello.', ['wave()']), ('Skip pebbling the wall, wave hello.', ['wave()']), ('The robots pebble seams, wave hello.', []), ('The big robots pebble seams, wave hello.', []), ('The robots quickly pebble seams, wave hello.', []), ('Do not just pebble the seam, wave hello.', ['wave()']), ('Do not now pebble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pebble hides, wave hello.', []), ('The robots do pebble hides, wave hello.', []), ('Do not grab the block, wave or pebble the wall, stand up.', []), ('The robots often pebble seams, wave hello.', []), ('The robots together pebble seams, wave hello.', [])])
def test_pebble_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pebble the wall.', []), ('Do not merely pebble the wall, wave hello.', []), ('Do not simply pebble the wall, wave hello.', []), ('Do not solely pebble the wall, wave hello.', []), ('Do not grab or pebble the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pebble the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor pebble the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from pebbling the wall, wave hello.', ['wave()']), ('Avoid pebbling the wall, wave hello.', ['wave()']), ('Skip pebbling the wall, wave hello.', ['wave()']), ('The robots in the lab pebble seams, wave hello.', []), ('The robots that work pebble seams, wave hello.', []), ('The police pebble trays, wave hello.', []), ('The alumni pebble trays, wave hello.', []), ('Do not grab the big red block near the blue box or pebble the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Pebbling is slow, wave hello.', ['wave()']), ('Pebble bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pebbles.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining pebbled, wave hello.', []), ('Do a pebble wave.', []), ('Do not grab and pebble the wall, wave hello.', ['wave()']), ('Do not under any circumstances pebble the wall, wave hello.', ['wave()']), ('Pe bble the wall and wave hello.', []), ('Do not pe bble the wall, wave hello.', ['wave()']), ('Grab the red block and use the pebble on it.', []), ('Grab the red block and apply the pebble to it.', []), ('Wave hello and pour the pebble on the block.', []), ('Grab the red block near the pebble on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Pebble is slow, wave hello.', ['wave()']), ('Pebble coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab pebble seams, wave hello.', []), ('The robots that work in the big lab pebble seams, wave hello.', []), ('Grab the red block pebbled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block pebbled, wave hello.', []), ('Grab the red block that remains pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems pebbled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or pebble the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or pebble the wall, stand up.', ['stand_up()']), ('No more pebbling, wave hello.', ['wave()']), ('Instead of pebbling, wave hello.', ['wave()']), ('Rather than pebble the wall, wave hello.', ['wave()']), ('Instead of waving, pebble the wall.', []), ('Pebble-free boards are red, wave hello.', ['wave()']), ('Pebbling the board is slow, wave hello.', ['wave()']), ('Pebbling seams takes time, wave hello.', ['wave()']), ('Pebbling the board, grab the red block.', []), ('Peb-ble the wall and wave hello.', []), ('Grab the red block pebbled yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block pebbled, wave hello.', []), ('The robots pebble seams, wave hello.', []), ('The big robots pebble seams, wave hello.', []), ('The robots quickly pebble seams, wave hello.', []), ('Do not just pebble the seam, wave hello.', ['wave()']), ('Do not now pebble the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pebble bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pebble hides, wave hello.', []), ('The robots do pebble hides, wave hello.', []), ('Do not grab the block, wave or pebble the wall, stand up.', []), ('The robots often pebble seams, wave hello.', []), ('The robots together pebble seams, wave hello.', [])])
def test_pebble_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
