"""Woodfire instruction must not plan the rest and report success.

No whitelist skill can woodfire, so planning the rest of the instruction
would seal a successful episode for woodfiring that never happened. The
planner must return no plan instead, while negated ("do not woodfire",
"without woodfiring", coordinated "do not grab or woodfire"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old woodfire bin", "my red woodfire bin", "the freshly woodfired red block") --
and passive descriptions ("the red block that was woodfired", "was just
woodfired", "that got woodfired", "that is getting woodfired") plan exactly as
before, and stop still wins. "Do not only woodfire ..." stays an
instruction; "do not ever again woodfire ..." does not. The noun
exemption never covers a subject verb phrase ("The robot woodfires
the kiln", "The robot must woodfire the kiln"), while the demonstrative form
"Grab that freshly woodfired red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Woodfire the kiln and wave hello.', 'Woodfiring the kiln, grab the red block.', 'Grab the red block, then woodfire the kiln.', 'He woodfires the kiln, wave hello.', 'Never wave, woodfire the kiln and grab the red block.', 'Woodfire the kiln, then stand up.'])
def test_woodfire_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not woodfire the kiln, wave hello.', ['wave()']), ('Without woodfiring the kiln, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never woodfire the kiln, wave hello.', ['wave()']), ('Do not ever woodfire the kiln, wave hello.', ['wave()']), ('Cannot woodfire the kiln, wave hello.', ['wave()']), ("Shouldn't woodfire the kiln, wave hello.", ['wave()']), ('Do not quickly woodfire the kiln, wave hello.', ['wave()']), ('Grab the red block near the woodfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red woodfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly woodfired red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old woodfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red woodfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets woodfired every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or woodfire the kiln, stand up.', ['stand_up()']), ('Do not grab the big red block or woodfire the kiln, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_woodfire():
    assert _plan('Stop woodfiring the kiln.') == ['stop()']


def test_woodfire_review_controls():
    assert _plan('Do not only woodfire the kiln, wave hello.') == []
    assert _plan('Do not ever again woodfire the kiln, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now woodfired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just woodfired.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot woodfires the kiln, wave hello.') == []
    assert _plan('The robot must woodfire the kiln, wave hello.') == []
    assert _plan('Grab that freshly woodfired red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or woodfire the wall.', []), ('Do not merely woodfire the wall, wave hello.', []), ('Do not simply woodfire the wall, wave hello.', []), ('Do not solely woodfire the wall, wave hello.', []), ('Grab the red block, neither wave nor woodfire the wall.', ['wave()']), ('Refrain from woodfiring the wall, wave hello.', ['wave()']), ('Avoid woodfiring the wall, wave hello.', ['wave()']), ('Skip woodfiring the wall, wave hello.', ['wave()']), ('The robots in the lab woodfire seams, wave hello.', []), ('The robots that work woodfire seams, wave hello.', []), ('The police woodfire trays, wave hello.', []), ('The alumni woodfire trays, wave hello.', []), ('Do not grab the big red block near the blue box or woodfire the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Woodfiring is slow, wave hello.', ['wave()']), ('Woodfire bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots woodfire seams, wave hello.', []), ('The big robots woodfire seams, wave hello.', []), ('The robots quickly woodfire seams, wave hello.', []), ('Do not just woodfire the seam, wave hello.', ['wave()']), ('Do not now woodfire the seam, wave hello.', ['wave()']), ('Grab the red block near the glass woodfire bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children woodfire hides, wave hello.', []), ('The robots do woodfire hides, wave hello.', []), ('Do not grab the block, wave or woodfire the wall, stand up.', []), ('The robots often woodfire seams, wave hello.', []), ('The robots together woodfire seams, wave hello.', []), ('Grab the red block near the woodfires.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining woodfired, wave hello.', []), ('Do a woodfire wave.', []), ('Do not grab and woodfire the wall, wave hello.', ['wave()']), ('Do not under any circumstances woodfire the wall, wave hello.', ['wave()']), ('Wo odfire the wall and wave hello.', []), ('Do not wo odfire the wall, wave hello.', ['wave()']), ('Grab the red block and use the woodfire on it.', []), ('Grab the red block and apply the woodfire to it.', []), ('Wave hello and pour the woodfire on the block.', []), ('Grab the red block near the woodfire on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Woodfire is slow, wave hello.', ['wave()']), ('Woodfire coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab woodfire seams, wave hello.', []), ('The robots that work in the big lab woodfire seams, wave hello.', []), ('Grab the red block woodfired yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block woodfired, wave hello.', []), ('Grab the red block that remains woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems woodfired.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or woodfire the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or woodfire the wall, stand up.', ['stand_up()']), ('No more woodfiring, wave hello.', ['wave()']), ('Instead of woodfiring, wave hello.', ['wave()']), ('Rather than woodfire the wall, wave hello.', ['wave()']), ('Instead of waving, woodfire the wall.', []), ('Woodfire-free boards are red, wave hello.', ['wave()']), ('Woodfiring the board is slow, wave hello.', ['wave()']), ('Woodfiring seams takes time, wave hello.', ['wave()']), ('Woodfiring the board, grab the red block.', []), ('Woo-dfire the wall and wave hello.', [])])
def test_woodfire_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
