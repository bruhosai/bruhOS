"""Skive instruction must not plan the rest and report success.

No whitelist skill can skive, so planning the rest of the instruction
would seal a successful episode for skiving that never happened. The
planner must return no plan instead, while negated ("do not skive",
"without skiving", coordinated "do not grab or skive"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old skive bin", "my red skive bin", "the freshly skived red block") --
and passive descriptions ("the red block that was skived", "was just
skived", "that got skived", "that is getting skived") plan exactly as
before, and stop still wins. "Do not only skive ..." stays an
instruction; "do not ever again skive ..." does not. The noun
exemption never covers a subject verb phrase ("The robot skives
the leather", "The robot must skive the leather"), while the demonstrative form
"Grab that freshly skived red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Skive the leather and wave hello.', 'Skiving the leather, grab the red block.', 'Grab the red block, then skive the leather.', 'He skives the leather, wave hello.', 'Never wave, skive the leather and grab the red block.', 'Skive the leather, then stand up.'])
def test_skive_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not skive the leather, wave hello.', ['wave()']), ('Without skiving the leather, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never skive the leather, wave hello.', ['wave()']), ('Do not ever skive the leather, wave hello.', ['wave()']), ('Cannot skive the leather, wave hello.', ['wave()']), ("Shouldn't skive the leather, wave hello.", ['wave()']), ('Do not quickly skive the leather, wave hello.', ['wave()']), ('Grab the red block near the skive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red skive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly skived red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old skive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red skive bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was skived.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly skived.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got skived.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets skived every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting skived.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or skive the leather, stand up.', ['stand_up()']), ('Do not grab the big red block or skive the leather, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_skive():
    assert _plan('Stop skiving the leather.') == ['stop()']


def test_skive_review_controls():
    assert _plan('Do not only skive the leather, wave hello.') == []
    assert _plan('Do not ever again skive the leather, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now skived.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just skived.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot skives the leather, wave hello.') == []
    assert _plan('The robot must skive the leather, wave hello.') == []
    assert _plan('Grab that freshly skived red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or skive the wall.', []), ('Do not merely skive the wall, wave hello.', []), ('Do not simply skive the wall, wave hello.', []), ('Do not grab or skive the wall, wave hello.', ['wave()']), ('Do not grab the big red block or skive the wall, wave hello.', ['wave()']), ('The robots skive seams, wave hello.', []), ('The big robots skive seams, wave hello.', []), ('The robots quickly skive seams, wave hello.', []), ('Do not just skive the seam, wave hello.', ['wave()']), ('Do not now skive the seam, wave hello.', ['wave()']), ('Grab the red block near the glass skive bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_skive_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
