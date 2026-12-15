"""Pitfire instruction must not plan the rest and report success.

No whitelist skill can pitfire, so planning the rest of the instruction
would seal a successful episode for pitfiring that never happened. The
planner must return no plan instead, while negated ("do not pitfire",
"without pitfiring", coordinated "do not grab or pitfire"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old pitfire bin", "my red pitfire bin", "the freshly pitfired red block") --
and passive descriptions ("the red block that was pitfired", "was just
pitfired", "that got pitfired", "that is getting pitfired") plan exactly as
before, and stop still wins. "Do not only pitfire ..." stays an
instruction; "do not ever again pitfire ..." does not. The noun
exemption never covers a subject verb phrase ("The robot pitfires
the pot", "The robot must pitfire the pot"), while the demonstrative form
"Grab that freshly pitfired red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pitfire the pot and wave hello.', 'Pitfiring the pot, grab the red block.', 'Grab the red block, then pitfire the pot.', 'He pitfires the pot, wave hello.', 'Never wave, pitfire the pot and grab the red block.', 'Pitfire the pot, then stand up.'])
def test_pitfire_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pitfire the pot, wave hello.', ['wave()']), ('Without pitfiring the pot, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pitfire the pot, wave hello.', ['wave()']), ('Do not ever pitfire the pot, wave hello.', ['wave()']), ('Cannot pitfire the pot, wave hello.', ['wave()']), ("Shouldn't pitfire the pot, wave hello.", ['wave()']), ('Do not quickly pitfire the pot, wave hello.', ['wave()']), ('Grab the red block near the pitfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red pitfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly pitfired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old pitfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red pitfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets pitfired every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or pitfire the pot, stand up.', ['stand_up()']), ('Do not grab the big red block or pitfire the pot, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pitfire():
    assert _plan('Stop pitfiring the pot.') == ['stop()']


def test_pitfire_review_controls():
    assert _plan('Do not only pitfire the pot, wave hello.') == []
    assert _plan('Do not ever again pitfire the pot, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now pitfired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just pitfired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot pitfires the pot, wave hello.') == []
    assert _plan('The robot must pitfire the pot, wave hello.') == []
    assert _plan('Grab that freshly pitfired red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or pitfire the wall.', []), ('Do not merely pitfire the wall, wave hello.', []), ('Do not simply pitfire the wall, wave hello.', []), ('Do not solely pitfire the wall, wave hello.', []), ('Grab the red block, neither wave nor pitfire the wall.', ['wave()']), ('Refrain from pitfiring the wall, wave hello.', ['wave()']), ('Avoid pitfiring the wall, wave hello.', ['wave()']), ('Skip pitfiring the wall, wave hello.', ['wave()']), ('The robots in the lab pitfire seams, wave hello.', []), ('The robots that work pitfire seams, wave hello.', []), ('The police pitfire trays, wave hello.', []), ('The alumni pitfire trays, wave hello.', []), ('Do not grab the big red block near the blue box or pitfire the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Pitfiring is slow, wave hello.', ['wave()']), ('Pitfire bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots pitfire seams, wave hello.', []), ('The big robots pitfire seams, wave hello.', []), ('The robots quickly pitfire seams, wave hello.', []), ('Do not just pitfire the seam, wave hello.', ['wave()']), ('Do not now pitfire the seam, wave hello.', ['wave()']), ('Grab the red block near the glass pitfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children pitfire hides, wave hello.', []), ('The robots do pitfire hides, wave hello.', []), ('Do not grab the block, wave or pitfire the wall, stand up.', []), ('The robots often pitfire seams, wave hello.', []), ('The robots together pitfire seams, wave hello.', []), ('Grab the red block near the pitfires.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining pitfired, wave hello.', []), ('Do a pitfire wave.', []), ('Do not grab and pitfire the wall, wave hello.', ['wave()']), ('Do not under any circumstances pitfire the wall, wave hello.', ['wave()']), ('Pi tfire the wall and wave hello.', []), ('Do not pi tfire the wall, wave hello.', ['wave()']), ('Grab the red block and use the pitfire on it.', []), ('Grab the red block and apply the pitfire to it.', []), ('Wave hello and pour the pitfire on the block.', []), ('Grab the red block near the pitfire on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Pitfire is slow, wave hello.', ['wave()']), ('Pitfire coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab pitfire seams, wave hello.', []), ('The robots that work in the big lab pitfire seams, wave hello.', []), ('Grab the red block pitfired yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block pitfired, wave hello.', []), ('Grab the red block that remains pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems pitfired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or pitfire the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or pitfire the wall, stand up.', ['stand_up()']), ('No more pitfiring, wave hello.', ['wave()']), ('Instead of pitfiring, wave hello.', ['wave()']), ('Rather than pitfire the wall, wave hello.', ['wave()']), ('Instead of waving, pitfire the wall.', []), ('Pitfire-free boards are red, wave hello.', ['wave()']), ('Pitfiring the board is slow, wave hello.', ['wave()']), ('Pitfiring seams takes time, wave hello.', ['wave()']), ('Pitfiring the board, grab the red block.', []), ('Pit-fire the wall and wave hello.', [])])
def test_pitfire_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
