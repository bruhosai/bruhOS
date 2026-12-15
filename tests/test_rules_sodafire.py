"""Sodafire instruction must not plan the rest and report success.

No whitelist skill can sodafire, so planning the rest of the instruction
would seal a successful episode for sodafiring that never happened. The
planner must return no plan instead, while negated ("do not sodafire",
"without sodafiring", coordinated "do not grab or sodafire"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sodafire bin", "my red sodafire bin", "the freshly sodafired red block") --
and passive descriptions ("the red block that was sodafired", "was just
sodafired", "that got sodafired", "that is getting sodafired") plan exactly as
before, and stop still wins. "Do not only sodafire ..." stays an
instruction; "do not ever again sodafire ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sodafires
the pot", "The robot must sodafire the pot"), while the demonstrative form
"Grab that freshly sodafired red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sodafire the pot and wave hello.', 'Sodafiring the pot, grab the red block.', 'Grab the red block, then sodafire the pot.', 'He sodafires the pot, wave hello.', 'Never wave, sodafire the pot and grab the red block.', 'Sodafire the pot, then stand up.'])
def test_sodafire_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sodafire the pot, wave hello.', ['wave()']), ('Without sodafiring the pot, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sodafire the pot, wave hello.', ['wave()']), ('Do not ever sodafire the pot, wave hello.', ['wave()']), ('Cannot sodafire the pot, wave hello.', ['wave()']), ("Shouldn't sodafire the pot, wave hello.", ['wave()']), ('Do not quickly sodafire the pot, wave hello.', ['wave()']), ('Grab the red block near the sodafire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sodafire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sodafired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sodafire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sodafire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sodafired every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sodafire the pot, stand up.', ['stand_up()']), ('Do not grab the big red block or sodafire the pot, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sodafire():
    assert _plan('Stop sodafiring the pot.') == ['stop()']


def test_sodafire_review_controls():
    assert _plan('Do not only sodafire the pot, wave hello.') == []
    assert _plan('Do not ever again sodafire the pot, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sodafired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sodafired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sodafires the pot, wave hello.') == []
    assert _plan('The robot must sodafire the pot, wave hello.') == []
    assert _plan('Grab that freshly sodafired red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sodafire the wall.', []), ('Do not merely sodafire the wall, wave hello.', []), ('Do not simply sodafire the wall, wave hello.', []), ('Do not solely sodafire the wall, wave hello.', []), ('Grab the red block, neither wave nor sodafire the wall.', ['wave()']), ('Refrain from sodafiring the wall, wave hello.', ['wave()']), ('Avoid sodafiring the wall, wave hello.', ['wave()']), ('Skip sodafiring the wall, wave hello.', ['wave()']), ('The robots in the lab sodafire seams, wave hello.', []), ('The robots that work sodafire seams, wave hello.', []), ('The police sodafire trays, wave hello.', []), ('The alumni sodafire trays, wave hello.', []), ('Do not grab the big red block near the blue box or sodafire the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Sodafiring is slow, wave hello.', ['wave()']), ('Sodafire bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots sodafire seams, wave hello.', []), ('The big robots sodafire seams, wave hello.', []), ('The robots quickly sodafire seams, wave hello.', []), ('Do not just sodafire the seam, wave hello.', ['wave()']), ('Do not now sodafire the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sodafire bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children sodafire hides, wave hello.', []), ('The robots do sodafire hides, wave hello.', []), ('Do not grab the block, wave or sodafire the wall, stand up.', []), ('The robots often sodafire seams, wave hello.', []), ('The robots together sodafire seams, wave hello.', []), ('Grab the red block near the sodafires.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining sodafired, wave hello.', []), ('Do a sodafire wave.', []), ('Do not grab and sodafire the wall, wave hello.', ['wave()']), ('Do not under any circumstances sodafire the wall, wave hello.', ['wave()']), ('So dafire the wall and wave hello.', []), ('Do not so dafire the wall, wave hello.', ['wave()']), ('Grab the red block and use the sodafire on it.', []), ('Grab the red block and apply the sodafire to it.', []), ('Wave hello and pour the sodafire on the block.', []), ('Grab the red block near the sodafire on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Sodafire is slow, wave hello.', ['wave()']), ('Sodafire coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab sodafire seams, wave hello.', []), ('The robots that work in the big lab sodafire seams, wave hello.', []), ('Grab the red block sodafired yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block sodafired, wave hello.', []), ('Grab the red block that remains sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems sodafired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or sodafire the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or sodafire the wall, stand up.', ['stand_up()']), ('No more sodafiring, wave hello.', ['wave()']), ('Instead of sodafiring, wave hello.', ['wave()']), ('Rather than sodafire the wall, wave hello.', ['wave()']), ('Instead of waving, sodafire the wall.', []), ('Sodafire-free boards are red, wave hello.', ['wave()']), ('Sodafiring the board is slow, wave hello.', ['wave()']), ('Sodafiring seams takes time, wave hello.', ['wave()']), ('Sodafiring the board, grab the red block.', []), ('Sod-afire the wall and wave hello.', [])])
def test_sodafire_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
