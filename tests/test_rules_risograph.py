"""Risograph instruction must not plan the rest and report success.

No whitelist skill can risograph, so planning the rest of the instruction
would seal a successful episode for risographing that never happened. The
planner must return no plan instead, while negated ("do not risograph",
"without risographing", coordinated "do not grab or risograph"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old risograph bin", "my red risograph bin", "the freshly risographed red block") --
and passive descriptions ("the red block that was risographed", "was just
risographed", "that got risographed", "that is getting risographed") plan exactly as
before, and stop still wins. "Do not only risograph ..." stays an
instruction; "do not ever again risograph ..." does not. The noun
exemption never covers a subject verb phrase ("The robot risographs
the poster", "The robot must risograph the poster"), while the demonstrative form
"Grab that freshly risographed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Risograph the poster and wave hello.', 'Risographing the poster, grab the red block.', 'Grab the red block, then risograph the poster.', 'He risographs the poster, wave hello.', 'Never wave, risograph the poster and grab the red block.', 'Risograph the poster, then stand up.'])
def test_risograph_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not risograph the poster, wave hello.', ['wave()']), ('Without risographing the poster, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never risograph the poster, wave hello.', ['wave()']), ('Do not ever risograph the poster, wave hello.', ['wave()']), ('Cannot risograph the poster, wave hello.', ['wave()']), ("Shouldn't risograph the poster, wave hello.", ['wave()']), ('Do not quickly risograph the poster, wave hello.', ['wave()']), ('Grab the red block near the risograph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red risograph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly risographed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old risograph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red risograph bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets risographed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or risograph the poster, stand up.', ['stand_up()']), ('Do not grab the big red block or risograph the poster, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_risograph():
    assert _plan('Stop risographing the poster.') == ['stop()']


def test_risograph_review_controls():
    assert _plan('Do not only risograph the poster, wave hello.') == []
    assert _plan('Do not ever again risograph the poster, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now risographed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just risographed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot risographs the poster, wave hello.') == []
    assert _plan('The robot must risograph the poster, wave hello.') == []
    assert _plan('Grab that freshly risographed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or risograph the wall.', []), ('Do not merely risograph the wall, wave hello.', []), ('Do not simply risograph the wall, wave hello.', []), ('Do not solely risograph the wall, wave hello.', []), ('Grab the red block, neither wave nor risograph the wall.', ['wave()']), ('Refrain from risographing the wall, wave hello.', ['wave()']), ('Avoid risographing the wall, wave hello.', ['wave()']), ('Skip risographing the wall, wave hello.', ['wave()']), ('The robots in the lab risograph seams, wave hello.', []), ('The robots that work risograph seams, wave hello.', []), ('The police risograph trays, wave hello.', []), ('The alumni risograph trays, wave hello.', []), ('Do not grab the big red block near the blue box or risograph the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently risographed.', ['walk_toward(target=red_block)', 'grab()']), ('Risographing is slow, wave hello.', ['wave()']), ('Risograph bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots risograph seams, wave hello.', []), ('The big robots risograph seams, wave hello.', []), ('The robots quickly risograph seams, wave hello.', []), ('Do not just risograph the seam, wave hello.', ['wave()']), ('Do not now risograph the seam, wave hello.', ['wave()']), ('Grab the red block near the glass risograph bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children risograph hides, wave hello.', []), ('The robots do risograph hides, wave hello.', []), ('Do not grab the block, wave or risograph the wall, stand up.', []), ('The robots often risograph seams, wave hello.', []), ('The robots together risograph seams, wave hello.', [])])
def test_risograph_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
