"""Masticate instruction must not plan the rest and report success.

No whitelist skill can masticate, so planning the rest of the instruction
would seal a successful episode for masticating that never happened. The
planner must return no plan instead, while negated ("do not masticate",
"without masticating", coordinated "do not grab or masticate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old masticate bin", "my red masticate bin", "the freshly masticated red block") --
and passive descriptions ("the red block that was masticated", "was just
masticated", "that got masticated", "that is getting masticated") plan exactly as
before, and stop still wins. "Do not only masticate ..." stays an
instruction; "do not ever again masticate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot masticates
the rubber", "The robot must masticate the rubber"), while the demonstrative form
"Grab that freshly masticated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Masticate the rubber and wave hello.', 'Masticating the rubber, grab the red block.', 'Grab the red block, then masticate the rubber.', 'He masticates the rubber, wave hello.', 'Never wave, masticate the rubber and grab the red block.', 'Masticate the rubber, then stand up.'])
def test_masticate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not masticate the rubber, wave hello.', ['wave()']), ('Without masticating the rubber, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never masticate the rubber, wave hello.', ['wave()']), ('Do not ever masticate the rubber, wave hello.', ['wave()']), ('Cannot masticate the rubber, wave hello.', ['wave()']), ("Shouldn't masticate the rubber, wave hello.", ['wave()']), ('Do not quickly masticate the rubber, wave hello.', ['wave()']), ('Grab the red block near the masticate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red masticate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly masticated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old masticate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red masticate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was masticated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly masticated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got masticated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets masticated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting masticated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or masticate the rubber, stand up.', ['stand_up()']), ('Do not grab the big red block or masticate the rubber, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_masticate():
    assert _plan('Stop masticating the rubber.') == ['stop()']


def test_masticate_review_controls():
    assert _plan('Do not only masticate the rubber, wave hello.') == []
    assert _plan('Do not ever again masticate the rubber, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now masticated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just masticated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot masticates the rubber, wave hello.') == []
    assert _plan('The robot must masticate the rubber, wave hello.') == []
    assert _plan('Grab that freshly masticated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or masticate the wall.', []), ('Do not merely masticate the wall, wave hello.', []), ('Do not simply masticate the wall, wave hello.', []), ('Do not grab or masticate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or masticate the wall, wave hello.', ['wave()']), ('The robots masticate seams, wave hello.', []), ('The big robots masticate seams, wave hello.', []), ('The robots quickly masticate seams, wave hello.', []), ('Do not just masticate the seam, wave hello.', ['wave()']), ('Do not now masticate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass masticate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children masticate hides, wave hello.', []), ('The robots do masticate hides, wave hello.', []), ('Do not grab the block, wave or masticate the wall, stand up.', [])])
def test_masticate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
