"""Fumigate instruction must not plan the rest and report success.

No whitelist skill can fumigate, so planning the rest of the instruction
would seal a successful episode for fumigating that never happened. The
planner must return no plan instead, while negated ("do not fumigate",
"without fumigating", coordinated "do not grab or fumigate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
fumigate bin", "my red fumigate bin", "the freshly fumigated red block") --
and passive descriptions ("the red block that was fumigated", "was just
fumigated", "that got fumigated", "that is getting fumigated") plan exactly as
before, and stop still wins. "Do not only fumigate ..." stays an
instruction; "do not ever again fumigate ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Fumigate the room and wave hello.', 'Fumigating the room, grab the red block.', 'Grab the red block, then fumigate the room.', 'He fumigates the room, wave hello.', 'Never wave, fumigate the room and grab the red block.', 'Fumigate the room, then stand up.'])
def test_fumigate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not fumigate the room, wave hello.', ['wave()']), ('Without fumigating the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never fumigate the room, wave hello.', ['wave()']), ('Do not ever fumigate the room, wave hello.', ['wave()']), ('Cannot fumigate the room, wave hello.', ['wave()']), ("Shouldn't fumigate the room, wave hello.", ['wave()']), ('Do not quickly fumigate the room, wave hello.', ['wave()']), ('Grab the red block near the fumigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red fumigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly fumigated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new fumigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red fumigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was fumigated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly fumigated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got fumigated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets fumigated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting fumigated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or fumigate the room, stand up.', ['stand_up()']), ('Do not grab the big red block or fumigate the room, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_fumigate():
    assert _plan('Stop fumigating the room.') == ['stop()']


def test_fumigate_review_controls():
    assert _plan('Do not only fumigate the room, wave hello.') == []
    assert _plan('Do not ever again fumigate the room, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright fumigate bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now fumigated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just fumigated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got fumigated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again fumigate the room, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot fumigates the room, wave hello.', []), ('The robot must fumigate the room, wave hello.', []), ('My robot fumigates the room, wave hello.', []), ('Grab that freshly fumigated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again fumigate the room, wave hello.', ['wave()']), ('Do not only fumigate the room, wave hello.', []), ('Grab the red block near the big shiny new red fumigate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just fumigated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now fumigated.', ['walk_toward(target=red_block)', 'grab()'])])
def test_fumigate_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or fumigate the wall.', []), ('Do not merely fumigate the wall, wave hello.', []), ('Do not simply fumigate the wall, wave hello.', []), ('Do not grab or fumigate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or fumigate the wall, wave hello.', ['wave()']), ('The robots fumigate seams, wave hello.', []), ('The big robots fumigate seams, wave hello.', []), ('The robots quickly fumigate seams, wave hello.', []), ('Do not just fumigate the seam, wave hello.', ['wave()']), ('Do not now fumigate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass fumigate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_fumigate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
