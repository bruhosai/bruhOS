"""Cohobate instruction must not plan the rest and report success.

No whitelist skill can cohobate, so planning the rest of the instruction
would seal a successful episode for cohobating that never happened. The
planner must return no plan instead, while negated ("do not cohobate",
"without cohobating", coordinated "do not grab or cohobate"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cohobate bin", "my red cohobate bin", "the freshly cohobated red block") --
and passive descriptions ("the red block that was cohobated", "was just
cohobated", "that got cohobated", "that is getting cohobated") plan exactly as
before, and stop still wins. "Do not only cohobate ..." stays an
instruction; "do not ever again cohobate ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cohobates
the spirit", "The robot must cohobate the spirit"), while the demonstrative form
"Grab that freshly cohobated red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cohobate the spirit and wave hello.', 'Cohobating the spirit, grab the red block.', 'Grab the red block, then cohobate the spirit.', 'He cohobates the spirit, wave hello.', 'Never wave, cohobate the spirit and grab the red block.', 'Cohobate the spirit, then stand up.'])
def test_cohobate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cohobate the spirit, wave hello.', ['wave()']), ('Without cohobating the spirit, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cohobate the spirit, wave hello.', ['wave()']), ('Do not ever cohobate the spirit, wave hello.', ['wave()']), ('Cannot cohobate the spirit, wave hello.', ['wave()']), ("Shouldn't cohobate the spirit, wave hello.", ['wave()']), ('Do not quickly cohobate the spirit, wave hello.', ['wave()']), ('Grab the red block near the cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cohobated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cohobated every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cohobate the spirit, stand up.', ['stand_up()']), ('Do not grab the big red block or cohobate the spirit, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cohobate():
    assert _plan('Stop cohobating the spirit.') == ['stop()']


def test_cohobate_review_controls():
    assert _plan('Do not only cohobate the spirit, wave hello.') == []
    assert _plan('Do not ever again cohobate the spirit, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cohobated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cohobated.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cohobates the spirit, wave hello.') == []
    assert _plan('The robot must cohobate the spirit, wave hello.') == []
    assert _plan('Grab that freshly cohobated red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cohobate the wall.', []), ('Do not merely cohobate the wall, wave hello.', []), ('Do not simply cohobate the wall, wave hello.', []), ('Do not solely cohobate the wall, wave hello.', []), ('Do not grab or cohobate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or cohobate the wall, wave hello.', ['wave()']), ('The robots cohobate seams, wave hello.', []), ('The big robots cohobate seams, wave hello.', []), ('The robots quickly cohobate seams, wave hello.', []), ('Do not just cohobate the seam, wave hello.', ['wave()']), ('Do not now cohobate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cohobate hides, wave hello.', []), ('The robots do cohobate hides, wave hello.', []), ('Do not grab the block, wave or cohobate the wall, stand up.', [])])
def test_cohobate_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cohobate the wall.', []), ('Do not merely cohobate the wall, wave hello.', []), ('Do not simply cohobate the wall, wave hello.', []), ('Do not solely cohobate the wall, wave hello.', []), ('Do not grab or cohobate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or cohobate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor cohobate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from cohobating the wall, wave hello.', ['wave()']), ('Avoid cohobating the wall, wave hello.', ['wave()']), ('Skip cohobating the wall, wave hello.', ['wave()']), ('The robots cohobate seams, wave hello.', []), ('The big robots cohobate seams, wave hello.', []), ('The robots quickly cohobate seams, wave hello.', []), ('Do not just cohobate the seam, wave hello.', ['wave()']), ('Do not now cohobate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cohobate hides, wave hello.', []), ('The robots do cohobate hides, wave hello.', []), ('Do not grab the block, wave or cohobate the wall, stand up.', []), ('The robots often cohobate seams, wave hello.', []), ('The robots together cohobate seams, wave hello.', [])])
def test_cohobate_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cohobate the wall.', []), ('Do not merely cohobate the wall, wave hello.', []), ('Do not simply cohobate the wall, wave hello.', []), ('Do not solely cohobate the wall, wave hello.', []), ('Do not grab or cohobate the wall, wave hello.', ['wave()']), ('Do not grab the big red block or cohobate the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor cohobate the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from cohobating the wall, wave hello.', ['wave()']), ('Avoid cohobating the wall, wave hello.', ['wave()']), ('Skip cohobating the wall, wave hello.', ['wave()']), ('The robots in the lab cohobate seams, wave hello.', []), ('The robots that work cohobate seams, wave hello.', []), ('The police cohobate trays, wave hello.', []), ('The alumni cohobate trays, wave hello.', []), ('Do not grab the big red block near the blue box or cohobate the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Cohobating is slow, wave hello.', ['wave()']), ('Cohobate bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the cohobates.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining cohobated, wave hello.', []), ('Do a cohobate wave.', []), ('Do not grab and cohobate the wall, wave hello.', ['wave()']), ('Do not under any circumstances cohobate the wall, wave hello.', ['wave()']), ('Co hobate the wall and wave hello.', []), ('Do not co hobate the wall, wave hello.', ['wave()']), ('Grab the red block and use the cohobate on it.', []), ('Grab the red block and apply the cohobate to it.', []), ('Wave hello and pour the cohobate on the block.', []), ('Grab the red block near the cohobate on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Cohobate is slow, wave hello.', ['wave()']), ('Cohobate coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab cohobate seams, wave hello.', []), ('The robots that work in the big lab cohobate seams, wave hello.', []), ('Grab the red block cohobated yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block cohobated, wave hello.', []), ('Grab the red block that remains cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems cohobated.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or cohobate the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or cohobate the wall, stand up.', ['stand_up()']), ('No more cohobating, wave hello.', ['wave()']), ('Instead of cohobating, wave hello.', ['wave()']), ('Rather than cohobate the wall, wave hello.', ['wave()']), ('Instead of waving, cohobate the wall.', []), ('Cohobate-free boards are red, wave hello.', ['wave()']), ('The robots cohobate seams, wave hello.', []), ('The big robots cohobate seams, wave hello.', []), ('The robots quickly cohobate seams, wave hello.', []), ('Do not just cohobate the seam, wave hello.', ['wave()']), ('Do not now cohobate the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cohobate bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cohobate hides, wave hello.', []), ('The robots do cohobate hides, wave hello.', []), ('Do not grab the block, wave or cohobate the wall, stand up.', []), ('The robots often cohobate seams, wave hello.', []), ('The robots together cohobate seams, wave hello.', [])])
def test_cohobate_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
