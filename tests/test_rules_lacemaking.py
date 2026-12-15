"""Lacemaking instruction must not plan the rest and report success.

No whitelist skill can lacemaking, so planning the rest of the instruction
would seal a successful episode for lacemakinging that never happened. The
planner must return no plan instead, while negated ("do not lacemaking",
"without lacemakinging", coordinated "do not grab or lacemaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old lacemaking bin", "my red lacemaking bin", "the freshly lacemakinged red block") --
and passive descriptions ("the red block that was lacemakinged", "was just
lacemakinged", "that got lacemakinged", "that is getting lacemakinged") plan exactly as
before, and stop still wins. "Do not only lacemaking ..." stays an
instruction; "do not ever again lacemaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lacemakings
the doily", "The robot must lacemaking the doily"), while the demonstrative form
"Grab that freshly lacemakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lacemaking the doily and wave hello.', 'Lacemakinging the doily, grab the red block.', 'Grab the red block, then lacemaking the doily.', 'He lacemakings the doily, wave hello.', 'Never wave, lacemaking the doily and grab the red block.', 'Lacemaking the doily, then stand up.'])
def test_lacemaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lacemaking the doily, wave hello.', ['wave()']), ('Without lacemakinging the doily, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lacemaking the doily, wave hello.', ['wave()']), ('Do not ever lacemaking the doily, wave hello.', ['wave()']), ('Cannot lacemaking the doily, wave hello.', ['wave()']), ("Shouldn't lacemaking the doily, wave hello.", ['wave()']), ('Do not quickly lacemaking the doily, wave hello.', ['wave()']), ('Grab the red block near the lacemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red lacemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly lacemakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old lacemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red lacemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets lacemakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or lacemaking the doily, stand up.', ['stand_up()']), ('Do not grab the big red block or lacemaking the doily, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lacemaking():
    assert _plan('Stop lacemakinging the doily.') == ['stop()']


def test_lacemaking_review_controls():
    assert _plan('Do not only lacemaking the doily, wave hello.') == []
    assert _plan('Do not ever again lacemaking the doily, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now lacemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just lacemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lacemakings the doily, wave hello.') == []
    assert _plan('The robot must lacemaking the doily, wave hello.') == []
    assert _plan('Grab that freshly lacemakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lacemaking the wall.', []), ('Do not merely lacemaking the wall, wave hello.', []), ('Do not simply lacemaking the wall, wave hello.', []), ('Do not solely lacemaking the wall, wave hello.', []), ('Grab the red block, neither wave nor lacemaking the wall.', ['wave()']), ('Refrain from lacemakinging the wall, wave hello.', ['wave()']), ('Avoid lacemakinging the wall, wave hello.', ['wave()']), ('Skip lacemakinging the wall, wave hello.', ['wave()']), ('The robots in the lab lacemaking seams, wave hello.', []), ('The robots that work lacemaking seams, wave hello.', []), ('The police lacemaking trays, wave hello.', []), ('The alumni lacemaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or lacemaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Lacemakinging is slow, wave hello.', ['wave()']), ('Lacemaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots lacemaking seams, wave hello.', []), ('The big robots lacemaking seams, wave hello.', []), ('The robots quickly lacemaking seams, wave hello.', []), ('Do not just lacemaking the seam, wave hello.', ['wave()']), ('Do not now lacemaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lacemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lacemaking hides, wave hello.', []), ('The robots do lacemaking hides, wave hello.', []), ('Do not grab the block, wave or lacemaking the wall, stand up.', []), ('The robots often lacemaking seams, wave hello.', []), ('The robots together lacemaking seams, wave hello.', []), ('Grab the red block near the lacemakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining lacemakinged, wave hello.', []), ('Do a lacemaking wave.', []), ('Do not grab and lacemaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances lacemaking the wall, wave hello.', ['wave()']), ('La cemaking the wall and wave hello.', []), ('Do not la cemaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the lacemaking on it.', []), ('Grab the red block and apply the lacemaking to it.', []), ('Wave hello and pour the lacemaking on the block.', []), ('Grab the red block near the lacemaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Lacemaking is slow, wave hello.', ['wave()']), ('Lacemaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab lacemaking seams, wave hello.', []), ('The robots that work in the big lab lacemaking seams, wave hello.', []), ('Grab the red block lacemakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block lacemakinged, wave hello.', []), ('Grab the red block that remains lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems lacemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or lacemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or lacemaking the wall, stand up.', ['stand_up()']), ('No more lacemakinging, wave hello.', ['wave()']), ('Instead of lacemakinging, wave hello.', ['wave()']), ('Rather than lacemaking the wall, wave hello.', ['wave()']), ('Instead of waving, lacemaking the wall.', []), ('Lacemaking-free boards are red, wave hello.', ['wave()']), ('Lacemakinging the board is slow, wave hello.', ['wave()']), ('Lacemakinging seams takes time, wave hello.', ['wave()']), ('Lacemakinging the board, grab the red block.', []), ('Lac-emaking the wall and wave hello.', []), ('Do a lacemaking.', []), ('Make a lacemaking.', []), ('Perform a lacemaking.', []), ('Give it a lacemaking.', []), ('Do a lacemaking on the seam, wave hello.', []), ('Do a quick lacemaking, wave hello.', []), ('Do not do a lacemaking, wave hello.', ['wave()']), ('Never give it a lacemaking, wave hello.', ['wave()']), ('Grab the lacemaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a lacemaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot lacemaking pots, wave hello.', []), ('The robot lacemaking cloth, wave hello.', []), ('The big robot lacemaking pots, wave hello.', []), ('It lacemaking pots, wave hello.', []), ('The red lacemaking pots are red, wave hello.', ['wave()']), ('The lacemaking pots are red, wave hello.', ['wave()']), ('The robot lacemaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or lacemaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or lacemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or lacemaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or lacemaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, lacemaking the wall.', [])])
def test_lacemaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
