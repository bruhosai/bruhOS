"""Parge instruction must not plan the rest and report success.

No whitelist skill can parge, so planning the rest of the instruction
would seal a successful episode for parging that never happened. The
planner must return no plan instead, while negated ("do not parge",
"without parging", coordinated "do not grab or parge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old parge bin", "my red parge bin", "the freshly parged red block") --
and passive descriptions ("the red block that was parged", "was just
parged", "that got parged", "that is getting parged") plan exactly as
before, and stop still wins. "Do not only parge ..." stays an
instruction; "do not ever again parge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot parges
the wall", "The robot must parge the wall"), while the demonstrative form
"Grab that freshly parged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Parge the wall and wave hello.', 'Parging the wall, grab the red block.', 'Grab the red block, then parge the wall.', 'He parges the wall, wave hello.', 'Never wave, parge the wall and grab the red block.', 'Parge the wall, then stand up.'])
def test_parge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not parge the wall, wave hello.', ['wave()']), ('Without parging the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never parge the wall, wave hello.', ['wave()']), ('Do not ever parge the wall, wave hello.', ['wave()']), ('Cannot parge the wall, wave hello.', ['wave()']), ("Shouldn't parge the wall, wave hello.", ['wave()']), ('Do not quickly parge the wall, wave hello.', ['wave()']), ('Grab the red block near the parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly parged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets parged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting parged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or parge the wall, stand up.', ['stand_up()']), ('Do not grab the big red block or parge the wall, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_parge():
    assert _plan('Stop parging the wall.') == ['stop()']


def test_parge_review_controls():
    assert _plan('Do not only parge the wall, wave hello.') == []
    assert _plan('Do not ever again parge the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now parged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just parged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot parges the wall, wave hello.') == []
    assert _plan('The robot must parge the wall, wave hello.') == []
    assert _plan('Grab that freshly parged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or parge the wall.', []), ('Do not merely parge the wall, wave hello.', []), ('Do not simply parge the wall, wave hello.', []), ('Do not solely parge the wall, wave hello.', []), ('Grab the red block, neither wave nor parge the wall.', ['wave()']), ('Refrain from parging the wall, wave hello.', ['wave()']), ('Avoid parging the wall, wave hello.', ['wave()']), ('Skip parging the wall, wave hello.', ['wave()']), ('The robots in the lab parge seams, wave hello.', []), ('The robots that work parge seams, wave hello.', []), ('The police parge trays, wave hello.', []), ('The alumni parge trays, wave hello.', []), ('Do not grab the big red block near the blue box or parge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently parged.', ['walk_toward(target=red_block)', 'grab()']), ('Parging is slow, wave hello.', ['wave()']), ('Parge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots parge seams, wave hello.', []), ('The big robots parge seams, wave hello.', []), ('The robots quickly parge seams, wave hello.', []), ('Do not just parge the seam, wave hello.', ['wave()']), ('Do not now parge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children parge hides, wave hello.', []), ('The robots do parge hides, wave hello.', []), ('Do not grab the block, wave or parge the wall, stand up.', []), ('The robots often parge seams, wave hello.', []), ('The robots together parge seams, wave hello.', [])])
def test_parge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or parge the wall.', []), ('Do not merely parge the wall, wave hello.', []), ('Do not simply parge the wall, wave hello.', []), ('Do not solely parge the wall, wave hello.', []), ('Do not grab or parge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or parge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor parge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from parging the wall, wave hello.', ['wave()']), ('Avoid parging the wall, wave hello.', ['wave()']), ('Skip parging the wall, wave hello.', ['wave()']), ('The robots in the lab parge seams, wave hello.', []), ('The robots that work parge seams, wave hello.', []), ('The police parge trays, wave hello.', []), ('The alumni parge trays, wave hello.', []), ('Do not grab the big red block near the blue box or parge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently parged.', ['walk_toward(target=red_block)', 'grab()']), ('Parging is slow, wave hello.', ['wave()']), ('Parge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the parges.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining parged, wave hello.', []), ('Do a parge wave.', []), ('Do not grab and parge the wall, wave hello.', ['wave()']), ('Do not under any circumstances parge the wall, wave hello.', ['wave()']), ('Pa rge the wall and wave hello.', []), ('Do not pa rge the wall, wave hello.', ['wave()']), ('Grab the red block and use the parge on it.', []), ('Grab the red block and apply the parge to it.', []), ('Wave hello and pour the parge on the block.', []), ('Grab the red block near the parge on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Parge is slow, wave hello.', ['wave()']), ('Parge coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab parge seams, wave hello.', []), ('The robots that work in the big lab parge seams, wave hello.', []), ('Grab the red block parged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block parged, wave hello.', []), ('Grab the red block that remains parged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems parged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or parge the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or parge the wall, stand up.', ['stand_up()']), ('No more parging, wave hello.', ['wave()']), ('Instead of parging, wave hello.', ['wave()']), ('Rather than parge the wall, wave hello.', ['wave()']), ('Instead of waving, parge the wall.', []), ('Parge-free boards are red, wave hello.', ['wave()']), ('The robots parge seams, wave hello.', []), ('The big robots parge seams, wave hello.', []), ('The robots quickly parge seams, wave hello.', []), ('Do not just parge the seam, wave hello.', ['wave()']), ('Do not now parge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass parge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children parge hides, wave hello.', []), ('The robots do parge hides, wave hello.', []), ('Do not grab the block, wave or parge the wall, stand up.', []), ('The robots often parge seams, wave hello.', []), ('The robots together parge seams, wave hello.', [])])
def test_parge_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
