"""Shuttle instruction must not plan the rest and report success.

No whitelist skill can shuttle, so planning the rest of the instruction
would seal a successful episode for shuttling that never happened. The
planner must return no plan instead, while negated ("do not shuttle",
"without shuttling", coordinated "do not grab or shuttle"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old shuttle bin", "my red shuttle bin", "the freshly shuttled red block") --
and passive descriptions ("the red block that was shuttled", "was just
shuttled", "that got shuttled", "that is getting shuttled") plan exactly as
before, and stop still wins. "Do not only shuttle ..." stays an
instruction; "do not ever again shuttle ..." does not. The noun
exemption never covers a subject verb phrase ("The robot shuttles
the loom", "The robot must shuttle the loom"), while the demonstrative form
"Grab that freshly shuttled red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Shuttle the loom and wave hello.', 'Shuttling the loom, grab the red block.', 'Grab the red block, then shuttle the loom.', 'He shuttles the loom, wave hello.', 'Never wave, shuttle the loom and grab the red block.', 'Shuttle the loom, then stand up.'])
def test_shuttle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not shuttle the loom, wave hello.', ['wave()']), ('Without shuttling the loom, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never shuttle the loom, wave hello.', ['wave()']), ('Do not ever shuttle the loom, wave hello.', ['wave()']), ('Cannot shuttle the loom, wave hello.', ['wave()']), ("Shouldn't shuttle the loom, wave hello.", ['wave()']), ('Do not quickly shuttle the loom, wave hello.', ['wave()']), ('Grab the red block near the shuttle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shuttle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly shuttled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old shuttle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red shuttle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets shuttled every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or shuttle the loom, stand up.', ['stand_up()']), ('Do not grab the big red block or shuttle the loom, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shuttle():
    assert _plan('Stop shuttling the loom.') == ['stop()']


def test_shuttle_review_controls():
    assert _plan('Do not only shuttle the loom, wave hello.') == []
    assert _plan('Do not ever again shuttle the loom, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now shuttled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just shuttled.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot shuttles the loom, wave hello.') == []
    assert _plan('The robot must shuttle the loom, wave hello.') == []
    assert _plan('Grab that freshly shuttled red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or shuttle the wall.', []), ('Do not merely shuttle the wall, wave hello.', []), ('Do not simply shuttle the wall, wave hello.', []), ('Do not solely shuttle the wall, wave hello.', []), ('Do not grab or shuttle the wall, wave hello.', ['wave()']), ('Do not grab the big red block or shuttle the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor shuttle the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from shuttling the wall, wave hello.', ['wave()']), ('Avoid shuttling the wall, wave hello.', ['wave()']), ('Skip shuttling the wall, wave hello.', ['wave()']), ('The robots in the lab shuttle seams, wave hello.', []), ('The robots that work shuttle seams, wave hello.', []), ('The police shuttle trays, wave hello.', []), ('The alumni shuttle trays, wave hello.', []), ('Do not grab the big red block near the blue box or shuttle the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently shuttled.', ['walk_toward(target=red_block)', 'grab()']), ('Shuttling is slow, wave hello.', ['wave()']), ('Shuttle bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the shuttles.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining shuttled, wave hello.', []), ('Do a shuttle wave.', []), ('Do not grab and shuttle the wall, wave hello.', ['wave()']), ('Do not under any circumstances shuttle the wall, wave hello.', ['wave()']), ('Sh uttle the wall and wave hello.', []), ('Do not sh uttle the wall, wave hello.', ['wave()']), ('Grab the red block and use the shuttle on it.', []), ('Grab the red block and apply the shuttle to it.', []), ('Wave hello and pour the shuttle on the block.', []), ('Grab the red block near the shuttle on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots shuttle seams, wave hello.', []), ('The big robots shuttle seams, wave hello.', []), ('The robots quickly shuttle seams, wave hello.', []), ('Do not just shuttle the seam, wave hello.', ['wave()']), ('Do not now shuttle the seam, wave hello.', ['wave()']), ('Grab the red block near the glass shuttle bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children shuttle hides, wave hello.', []), ('The robots do shuttle hides, wave hello.', []), ('Do not grab the block, wave or shuttle the wall, stand up.', []), ('The robots often shuttle seams, wave hello.', []), ('The robots together shuttle seams, wave hello.', [])])
def test_shuttle_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
