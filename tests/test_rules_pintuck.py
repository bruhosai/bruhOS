"""Pintuck instruction must not plan the rest and report success.

No whitelist skill can pintuck, so planning the rest of the instruction
would seal a successful episode for pintucking that never happened. The
planner must return no plan instead, while negated ("do not pintuck",
"without pintucking", coordinated "do not grab or pintuck"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
pintuck bin", "my red pintuck bin", "the freshly pintucked red block") --
and passive descriptions ("the red block that was pintucked", "was just
pintucked", "that got pintucked", "that is getting pintucked") plan exactly as
before, and stop still wins. "Do not only pintuck ..." stays an
instruction; "do not ever again pintuck ..." does not.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pintuck the blouse and wave hello.', 'Pintucking the blouse, grab the red block.', 'Grab the red block, then pintuck the blouse.', 'He pintucks the blouse, wave hello.', 'Never wave, pintuck the blouse and grab the red block.', 'Pintuck the blouse, then stand up.'])
def test_pintuck_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pintuck the blouse, wave hello.', ['wave()']), ('Without pintucking the blouse, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pintuck the blouse, wave hello.', ['wave()']), ('Do not ever pintuck the blouse, wave hello.', ['wave()']), ('Cannot pintuck the blouse, wave hello.', ['wave()']), ("Shouldn't pintuck the blouse, wave hello.", ['wave()']), ('Do not quickly pintuck the blouse, wave hello.', ['wave()']), ('Grab the red block near the pintuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pintuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pintucked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new pintuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pintuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pintucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pintucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pintucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pintucked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pintucked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pintuck the blouse, stand up.', ['stand_up()']), ('Do not grab the big red block or pintuck the blouse, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pintuck():
    assert _plan('Stop pintucking the blouse.') == ['stop()']


def test_pintuck_review_controls():
    assert _plan('Do not only pintuck the blouse, wave hello.') == []
    assert _plan('Do not ever again pintuck the blouse, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright pintuck bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now pintucked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pintucked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got pintucked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Never again pintuck the blouse, wave hello.') == ['wave()']


@pytest.mark.parametrize("text,expected", [('The robot pintucks the panel, wave hello.', []), ('The robot must pintuck the panel, wave hello.', []), ('My robot pintucks the panel, wave hello.', []), ('Grab that freshly pintucked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again pintuck the panel, wave hello.', ['wave()']), ('Do not only pintuck the panel, wave hello.', []), ('Grab the red block near the big shiny new red pintuck bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just pintucked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now pintucked.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pintuck_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('The robots pintuck seams, wave hello.', []), ('The big robots pintuck seams, wave hello.', []), ('The robots quickly pintuck seams, wave hello.', []), ('Do not just pintuck the seam, wave hello.', ['wave()']), ('Do not now pintuck the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pintuck bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pintuck_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pintuck the wall.', []), ('Do not merely pintuck the wall, wave hello.', []), ('Do not simply pintuck the wall, wave hello.', []), ('Do not grab or pintuck the wall, wave hello.', ['wave()']), ('Do not grab the big red block or pintuck the wall, wave hello.', ['wave()']), ('The robots pintuck seams, wave hello.', []), ('The big robots pintuck seams, wave hello.', []), ('The robots quickly pintuck seams, wave hello.', []), ('Do not just pintuck the seam, wave hello.', ['wave()']), ('Do not now pintuck the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pintuck bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_pintuck_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
