"""Blunge instruction must not plan the rest and report success.

No whitelist skill can blunge, so planning the rest of the instruction
would seal a successful episode for blunging that never happened. The
planner must return no plan instead, while negated ("do not blunge",
"without blunging", coordinated "do not grab or blunge"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old blunge bin", "my red blunge bin", "the freshly blunged red block") --
and passive descriptions ("the red block that was blunged", "was just
blunged", "that got blunged", "that is getting blunged") plan exactly as
before, and stop still wins. "Do not only blunge ..." stays an
instruction; "do not ever again blunge ..." does not. The noun
exemption never covers a subject verb phrase ("The robot blunges
the clay", "The robot must blunge the clay"), while the demonstrative form
"Grab that freshly blunged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Blunge the clay and wave hello.', 'Blunging the clay, grab the red block.', 'Grab the red block, then blunge the clay.', 'He blunges the clay, wave hello.', 'Never wave, blunge the clay and grab the red block.', 'Blunge the clay, then stand up.'])
def test_blunge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not blunge the clay, wave hello.', ['wave()']), ('Without blunging the clay, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never blunge the clay, wave hello.', ['wave()']), ('Do not ever blunge the clay, wave hello.', ['wave()']), ('Cannot blunge the clay, wave hello.', ['wave()']), ("Shouldn't blunge the clay, wave hello.", ['wave()']), ('Do not quickly blunge the clay, wave hello.', ['wave()']), ('Grab the red block near the blunge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red blunge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly blunged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old blunge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red blunge bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets blunged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or blunge the clay, stand up.', ['stand_up()']), ('Do not grab the big red block or blunge the clay, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blunge():
    assert _plan('Stop blunging the clay.') == ['stop()']


def test_blunge_review_controls():
    assert _plan('Do not only blunge the clay, wave hello.') == []
    assert _plan('Do not ever again blunge the clay, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now blunged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just blunged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot blunges the clay, wave hello.') == []
    assert _plan('The robot must blunge the clay, wave hello.') == []
    assert _plan('Grab that freshly blunged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or blunge the wall.', []), ('Do not merely blunge the wall, wave hello.', []), ('Do not simply blunge the wall, wave hello.', []), ('Do not solely blunge the wall, wave hello.', []), ('Do not grab or blunge the wall, wave hello.', ['wave()']), ('Do not grab the big red block or blunge the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor blunge the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from blunging the wall, wave hello.', ['wave()']), ('Avoid blunging the wall, wave hello.', ['wave()']), ('Skip blunging the wall, wave hello.', ['wave()']), ('The robots in the lab blunge seams, wave hello.', []), ('The robots that work blunge seams, wave hello.', []), ('The police blunge trays, wave hello.', []), ('The alumni blunge trays, wave hello.', []), ('Do not grab the big red block near the blue box or blunge the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently blunged.', ['walk_toward(target=red_block)', 'grab()']), ('Blunging is slow, wave hello.', ['wave()']), ('Blunge bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the blunges.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining blunged, wave hello.', []), ('Do a blunge wave.', []), ('Do not grab and blunge the wall, wave hello.', ['wave()']), ('Do not under any circumstances blunge the wall, wave hello.', ['wave()']), ('Bl unge the wall and wave hello.', []), ('Do not bl unge the wall, wave hello.', ['wave()']), ('Grab the red block and use the blunge on it.', []), ('Grab the red block and apply the blunge to it.', []), ('Wave hello and pour the blunge on the block.', []), ('Grab the red block near the blunge on the table.', ['walk_toward(target=red_block)', 'grab()']), ('The robots blunge seams, wave hello.', []), ('The big robots blunge seams, wave hello.', []), ('The robots quickly blunge seams, wave hello.', []), ('Do not just blunge the seam, wave hello.', ['wave()']), ('Do not now blunge the seam, wave hello.', ['wave()']), ('Grab the red block near the glass blunge bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children blunge hides, wave hello.', []), ('The robots do blunge hides, wave hello.', []), ('Do not grab the block, wave or blunge the wall, stand up.', []), ('The robots often blunge seams, wave hello.', []), ('The robots together blunge seams, wave hello.', [])])
def test_blunge_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
