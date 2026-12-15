"""Winemaking instruction must not plan the rest and report success.

No whitelist skill can winemaking, so planning the rest of the instruction
would seal a successful episode for winemakinging that never happened. The
planner must return no plan instead, while negated ("do not winemaking",
"without winemakinging", coordinated "do not grab or winemaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old winemaking bin", "my red winemaking bin", "the freshly winemakinged red block") --
and passive descriptions ("the red block that was winemakinged", "was just
winemakinged", "that got winemakinged", "that is getting winemakinged") plan exactly as
before, and stop still wins. "Do not only winemaking ..." stays an
instruction; "do not ever again winemaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot winemakings
the wine", "The robot must winemaking the wine"), while the demonstrative form
"Grab that freshly winemakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Winemaking the wine and wave hello.', 'Winemakinging the wine, grab the red block.', 'Grab the red block, then winemaking the wine.', 'He winemakings the wine, wave hello.', 'Never wave, winemaking the wine and grab the red block.', 'Winemaking the wine, then stand up.'])
def test_winemaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not winemaking the wine, wave hello.', ['wave()']), ('Without winemakinging the wine, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never winemaking the wine, wave hello.', ['wave()']), ('Do not ever winemaking the wine, wave hello.', ['wave()']), ('Cannot winemaking the wine, wave hello.', ['wave()']), ("Shouldn't winemaking the wine, wave hello.", ['wave()']), ('Do not quickly winemaking the wine, wave hello.', ['wave()']), ('Grab the red block near the winemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red winemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly winemakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old winemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red winemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets winemakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or winemaking the wine, stand up.', ['stand_up()']), ('Do not grab the big red block or winemaking the wine, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_winemaking():
    assert _plan('Stop winemakinging the wine.') == ['stop()']


def test_winemaking_review_controls():
    assert _plan('Do not only winemaking the wine, wave hello.') == []
    assert _plan('Do not ever again winemaking the wine, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now winemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just winemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot winemakings the wine, wave hello.') == []
    assert _plan('The robot must winemaking the wine, wave hello.') == []
    assert _plan('Grab that freshly winemakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or winemaking the wall.', []), ('Do not merely winemaking the wall, wave hello.', []), ('Do not simply winemaking the wall, wave hello.', []), ('Do not solely winemaking the wall, wave hello.', []), ('Grab the red block, neither wave nor winemaking the wall.', ['wave()']), ('Refrain from winemakinging the wall, wave hello.', ['wave()']), ('Avoid winemakinging the wall, wave hello.', ['wave()']), ('Skip winemakinging the wall, wave hello.', ['wave()']), ('The robots in the lab winemaking seams, wave hello.', []), ('The robots that work winemaking seams, wave hello.', []), ('The police winemaking trays, wave hello.', []), ('The alumni winemaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or winemaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Winemakinging is slow, wave hello.', ['wave()']), ('Winemaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots winemaking seams, wave hello.', []), ('The big robots winemaking seams, wave hello.', []), ('The robots quickly winemaking seams, wave hello.', []), ('Do not just winemaking the seam, wave hello.', ['wave()']), ('Do not now winemaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass winemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children winemaking hides, wave hello.', []), ('The robots do winemaking hides, wave hello.', []), ('Do not grab the block, wave or winemaking the wall, stand up.', []), ('The robots often winemaking seams, wave hello.', []), ('The robots together winemaking seams, wave hello.', []), ('Grab the red block near the winemakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining winemakinged, wave hello.', []), ('Do a winemaking wave.', []), ('Do not grab and winemaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances winemaking the wall, wave hello.', ['wave()']), ('Wi nemaking the wall and wave hello.', []), ('Do not wi nemaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the winemaking on it.', []), ('Grab the red block and apply the winemaking to it.', []), ('Wave hello and pour the winemaking on the block.', []), ('Grab the red block near the winemaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Winemaking is slow, wave hello.', ['wave()']), ('Winemaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab winemaking seams, wave hello.', []), ('The robots that work in the big lab winemaking seams, wave hello.', []), ('Grab the red block winemakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block winemakinged, wave hello.', []), ('Grab the red block that remains winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems winemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or winemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or winemaking the wall, stand up.', ['stand_up()']), ('No more winemakinging, wave hello.', ['wave()']), ('Instead of winemakinging, wave hello.', ['wave()']), ('Rather than winemaking the wall, wave hello.', ['wave()']), ('Instead of waving, winemaking the wall.', []), ('Winemaking-free boards are red, wave hello.', ['wave()']), ('Winemakinging the board is slow, wave hello.', ['wave()']), ('Winemakinging seams takes time, wave hello.', ['wave()']), ('Winemakinging the board, grab the red block.', []), ('Win-emaking the wall and wave hello.', []), ('Do a winemaking.', []), ('Make a winemaking.', []), ('Perform a winemaking.', []), ('Give it a winemaking.', []), ('Do a winemaking on the seam, wave hello.', []), ('Do a quick winemaking, wave hello.', []), ('Do not do a winemaking, wave hello.', ['wave()']), ('Never give it a winemaking, wave hello.', ['wave()']), ('Grab the winemaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a winemaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot winemaking pots, wave hello.', []), ('The robot winemaking cloth, wave hello.', []), ('The big robot winemaking pots, wave hello.', []), ('It winemaking pots, wave hello.', []), ('The red winemaking pots are red, wave hello.', ['wave()']), ('The winemaking pots are red, wave hello.', ['wave()']), ('The robot winemaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or winemaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or winemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or winemaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or winemaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, winemaking the wall.', [])])
def test_winemaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
