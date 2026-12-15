"""Pebbledash instruction must not plan the rest and report success.

No whitelist skill can pebbledash, so planning the rest of the instruction
would seal a successful episode for pebbledashing that never happened. The
planner must return no plan instead, while negated ("do not pebbledash",
"without pebbledashing", coordinated "do not grab or pebbledash"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pebbledash bin", "my red pebbledash bin", "the freshly pebbledashed red block") --
and passive descriptions ("the red block that was pebbledashed", "was just
pebbledashed", "that got pebbledashed", "that is getting pebbledashed") plan exactly as
before, and stop still wins. "Do not only pebbledash ..." stays an
instruction; "do not ever again pebbledash ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pebbledashes
the wall", "The robot must pebbledash the wall"), while the demonstrative form
"Grab that freshly pebbledashed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pebbledash the wall and wave hello.', 'Pebbledashing the wall, grab the red block.', 'Grab the red block, then pebbledash the wall.', 'He pebbledashes the wall, wave hello.', 'Never wave, pebbledash the wall and grab the red block.', 'Pebbledash the wall, then stand up.'])
def test_pebbledash_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pebbledash the wall, wave hello.', ['wave()']), ('Without pebbledashing the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pebbledash the wall, wave hello.', ['wave()']), ('Do not ever pebbledash the wall, wave hello.', ['wave()']), ('Cannot pebbledash the wall, wave hello.', ['wave()']), ("Shouldn't pebbledash the wall, wave hello.", ['wave()']), ('Do not quickly pebbledash the wall, wave hello.', ['wave()']), ('Grab the red block near the pebbledash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pebbledash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pebbledashed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pebbledash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pebbledash bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pebbledashed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pebbledash the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or pebbledash the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pebbledash():
    assert _plan('Stop pebbledashing the wall.') == ['stop()']


def test_pebbledash_review_controls():
    assert _plan('Do not only pebbledash the wall, wave hello.') == []
    assert _plan('Do not ever again pebbledash the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pebbledashed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pebbledashed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pebbledashes the wall, wave hello.') == []
    assert _plan('The robot must pebbledash the wall, wave hello.') == []
    assert _plan('Grab that freshly pebbledashed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pebbledash the wall.', []), ('Do not merely pebbledash the wall, wave hello.', []), ('Do not simply pebbledash the wall, wave hello.', []), ('Do not solely pebbledash the wall, wave hello.', []), ('Grab the red block, neither wave nor pebbledash the wall.', ['wave()']), ('Refrain from pebbledashing the wall, wave hello.', ['wave()']), ('Avoid pebbledashing the wall, wave hello.', ['wave()']), ('Skip pebbledashing the wall, wave hello.', ['wave()']), ('The robots in the lab pebbledash seams, wave hello.', []), ('The robots that work pebbledash seams, wave hello.', []), ('The police pebbledash trays, wave hello.', []), ('The alumni pebbledash trays, wave hello.', []), ('Do not grab the big red block near the blue box or pebbledash the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently pebbledashed.', ['walk_toward(target=red_block)', 'grab()']), ('Pebbledashing is slow, wave hello.', ['wave()']), ('Pebbledash bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots pebbledash seams, wave hello.', []), ('The big robots pebbledash seams, wave hello.', []), ('The robots quickly pebbledash seams, wave hello.', []), ('Do not just pebbledash the seam, wave hello.', ['wave()']), ('Do not now pebbledash the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pebbledash bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pebbledash hides, wave hello.', []), ('The robots do pebbledash hides, wave hello.', []), ('Do not grab the block, wave or pebbledash the wall, stand up.', []), ('The robots often pebbledash seams, wave hello.', []), ('The robots together pebbledash seams, wave hello.', [])])
def test_pebbledash_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
