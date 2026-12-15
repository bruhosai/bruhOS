"""Stonecarving instruction must not plan the rest and report success.

No whitelist skill can stonecarving, so planning the rest of the instruction
would seal a successful episode for stonecarvinging that never happened. The
planner must return no plan instead, while negated ("do not stonecarving",
"without stonecarvinging", coordinated "do not grab or stonecarving"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old stonecarving bin", "my red stonecarving bin", "the freshly stonecarvinged red block") --
and passive descriptions ("the red block that was stonecarvinged", "was just
stonecarvinged", "that got stonecarvinged", "that is getting stonecarvinged") plan exactly as
before, and stop still wins. "Do not only stonecarving ..." stays an
instruction; "do not ever again stonecarving ..." does not. The noun
exemption never covers a subject verb phrase ("The robot stonecarvings
the gargoyle", "The robot must stonecarving the gargoyle"), while the demonstrative form
"Grab that freshly stonecarvinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Stonecarving the gargoyle and wave hello.', 'Stonecarvinging the gargoyle, grab the red block.', 'Grab the red block, then stonecarving the gargoyle.', 'He stonecarvings the gargoyle, wave hello.', 'Never wave, stonecarving the gargoyle and grab the red block.', 'Stonecarving the gargoyle, then stand up.'])
def test_stonecarving_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not stonecarving the gargoyle, wave hello.', ['wave()']), ('Without stonecarvinging the gargoyle, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never stonecarving the gargoyle, wave hello.', ['wave()']), ('Do not ever stonecarving the gargoyle, wave hello.', ['wave()']), ('Cannot stonecarving the gargoyle, wave hello.', ['wave()']), ("Shouldn't stonecarving the gargoyle, wave hello.", ['wave()']), ('Do not quickly stonecarving the gargoyle, wave hello.', ['wave()']), ('Grab the red block near the stonecarving bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red stonecarving bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly stonecarvinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old stonecarving bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red stonecarving bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets stonecarvinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or stonecarving the gargoyle, stand up.', ['stand_up()']), ('Do not grab the big red block or stonecarving the gargoyle, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stonecarving():
    assert _plan('Stop stonecarvinging the gargoyle.') == ['stop()']


def test_stonecarving_review_controls():
    assert _plan('Do not only stonecarving the gargoyle, wave hello.') == []
    assert _plan('Do not ever again stonecarving the gargoyle, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now stonecarvinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just stonecarvinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot stonecarvings the gargoyle, wave hello.') == []
    assert _plan('The robot must stonecarving the gargoyle, wave hello.') == []
    assert _plan('Grab that freshly stonecarvinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or stonecarving the wall.', []), ('Do not merely stonecarving the wall, wave hello.', []), ('Do not simply stonecarving the wall, wave hello.', []), ('Do not solely stonecarving the wall, wave hello.', []), ('Grab the red block, neither wave nor stonecarving the wall.', ['wave()']), ('Refrain from stonecarvinging the wall, wave hello.', ['wave()']), ('Avoid stonecarvinging the wall, wave hello.', ['wave()']), ('Skip stonecarvinging the wall, wave hello.', ['wave()']), ('The robots in the lab stonecarving seams, wave hello.', []), ('The robots that work stonecarving seams, wave hello.', []), ('The police stonecarving trays, wave hello.', []), ('The alumni stonecarving trays, wave hello.', []), ('Do not grab the big red block near the blue box or stonecarving the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Stonecarvinging is slow, wave hello.', ['wave()']), ('Stonecarving bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots stonecarving seams, wave hello.', []), ('The big robots stonecarving seams, wave hello.', []), ('The robots quickly stonecarving seams, wave hello.', []), ('Do not just stonecarving the seam, wave hello.', ['wave()']), ('Do not now stonecarving the seam, wave hello.', ['wave()']), ('Grab the red block near the glass stonecarving bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children stonecarving hides, wave hello.', []), ('The robots do stonecarving hides, wave hello.', []), ('Do not grab the block, wave or stonecarving the wall, stand up.', []), ('The robots often stonecarving seams, wave hello.', []), ('The robots together stonecarving seams, wave hello.', []), ('Grab the red block near the stonecarvings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining stonecarvinged, wave hello.', []), ('Do a stonecarving wave.', []), ('Do not grab and stonecarving the wall, wave hello.', ['wave()']), ('Do not under any circumstances stonecarving the wall, wave hello.', ['wave()']), ('St onecarving the wall and wave hello.', []), ('Do not st onecarving the wall, wave hello.', ['wave()']), ('Grab the red block and use the stonecarving on it.', []), ('Grab the red block and apply the stonecarving to it.', []), ('Wave hello and pour the stonecarving on the block.', []), ('Grab the red block near the stonecarving on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Stonecarving is slow, wave hello.', ['wave()']), ('Stonecarving coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab stonecarving seams, wave hello.', []), ('The robots that work in the big lab stonecarving seams, wave hello.', []), ('Grab the red block stonecarvinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block stonecarvinged, wave hello.', []), ('Grab the red block that remains stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems stonecarvinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or stonecarving the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or stonecarving the wall, stand up.', ['stand_up()']), ('No more stonecarvinging, wave hello.', ['wave()']), ('Instead of stonecarvinging, wave hello.', ['wave()']), ('Rather than stonecarving the wall, wave hello.', ['wave()']), ('Instead of waving, stonecarving the wall.', []), ('Stonecarving-free boards are red, wave hello.', ['wave()']), ('Stonecarvinging the board is slow, wave hello.', ['wave()']), ('Stonecarvinging seams takes time, wave hello.', ['wave()']), ('Stonecarvinging the board, grab the red block.', []), ('Sto-necarving the wall and wave hello.', []), ('Do a stonecarving.', []), ('Make a stonecarving.', []), ('Perform a stonecarving.', []), ('Give it a stonecarving.', []), ('Do a stonecarving on the seam, wave hello.', []), ('Do a quick stonecarving, wave hello.', []), ('Do not do a stonecarving, wave hello.', ['wave()']), ('Never give it a stonecarving, wave hello.', ['wave()']), ('Grab the stonecarving bin.', ['walk_toward(target=box)', 'grab()']), ('Make a stonecarving bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot stonecarving pots, wave hello.', []), ('The robot stonecarving cloth, wave hello.', []), ('The big robot stonecarving pots, wave hello.', []), ('It stonecarving pots, wave hello.', []), ('The red stonecarving pots are red, wave hello.', ['wave()']), ('The stonecarving pots are red, wave hello.', ['wave()']), ('The robot stonecarving bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or stonecarving the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or stonecarving the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or stonecarving the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or stonecarving the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, stonecarving the wall.', [])])
def test_stonecarving_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
