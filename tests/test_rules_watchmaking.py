"""Watchmaking instruction must not plan the rest and report success.

No whitelist skill can watchmaking, so planning the rest of the instruction
would seal a successful episode for watchmakinging that never happened. The
planner must return no plan instead, while negated ("do not watchmaking",
"without watchmakinging", coordinated "do not grab or watchmaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old watchmaking bin", "my red watchmaking bin", "the freshly watchmakinged red block") --
and passive descriptions ("the red block that was watchmakinged", "was just
watchmakinged", "that got watchmakinged", "that is getting watchmakinged") plan exactly as
before, and stop still wins. "Do not only watchmaking ..." stays an
instruction; "do not ever again watchmaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot watchmakings
the watch", "The robot must watchmaking the watch"), while the demonstrative form
"Grab that freshly watchmakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Watchmaking the watch and wave hello.', 'Watchmakinging the watch, grab the red block.', 'Grab the red block, then watchmaking the watch.', 'He watchmakings the watch, wave hello.', 'Never wave, watchmaking the watch and grab the red block.', 'Watchmaking the watch, then stand up.'])
def test_watchmaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not watchmaking the watch, wave hello.', ['wave()']), ('Without watchmakinging the watch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never watchmaking the watch, wave hello.', ['wave()']), ('Do not ever watchmaking the watch, wave hello.', ['wave()']), ('Cannot watchmaking the watch, wave hello.', ['wave()']), ("Shouldn't watchmaking the watch, wave hello.", ['wave()']), ('Do not quickly watchmaking the watch, wave hello.', ['wave()']), ('Grab the red block near the watchmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red watchmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly watchmakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old watchmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red watchmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets watchmakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or watchmaking the watch, stand up.', ['stand_up()']), ('Do not grab the big red block or watchmaking the watch, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_watchmaking():
    assert _plan('Stop watchmakinging the watch.') == ['stop()']


def test_watchmaking_review_controls():
    assert _plan('Do not only watchmaking the watch, wave hello.') == []
    assert _plan('Do not ever again watchmaking the watch, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now watchmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just watchmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot watchmakings the watch, wave hello.') == []
    assert _plan('The robot must watchmaking the watch, wave hello.') == []
    assert _plan('Grab that freshly watchmakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or watchmaking the wall.', []), ('Do not merely watchmaking the wall, wave hello.', []), ('Do not simply watchmaking the wall, wave hello.', []), ('Do not solely watchmaking the wall, wave hello.', []), ('Grab the red block, neither wave nor watchmaking the wall.', ['wave()']), ('Refrain from watchmakinging the wall, wave hello.', ['wave()']), ('Avoid watchmakinging the wall, wave hello.', ['wave()']), ('Skip watchmakinging the wall, wave hello.', ['wave()']), ('The robots in the lab watchmaking seams, wave hello.', []), ('The robots that work watchmaking seams, wave hello.', []), ('The police watchmaking trays, wave hello.', []), ('The alumni watchmaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or watchmaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Watchmakinging is slow, wave hello.', ['wave()']), ('Watchmaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots watchmaking seams, wave hello.', []), ('The big robots watchmaking seams, wave hello.', []), ('The robots quickly watchmaking seams, wave hello.', []), ('Do not just watchmaking the seam, wave hello.', ['wave()']), ('Do not now watchmaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass watchmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children watchmaking hides, wave hello.', []), ('The robots do watchmaking hides, wave hello.', []), ('Do not grab the block, wave or watchmaking the wall, stand up.', []), ('The robots often watchmaking seams, wave hello.', []), ('The robots together watchmaking seams, wave hello.', []), ('Grab the red block near the watchmakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining watchmakinged, wave hello.', []), ('Do a watchmaking wave.', []), ('Do not grab and watchmaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances watchmaking the wall, wave hello.', ['wave()']), ('Wa tchmaking the wall and wave hello.', []), ('Do not wa tchmaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the watchmaking on it.', []), ('Grab the red block and apply the watchmaking to it.', []), ('Wave hello and pour the watchmaking on the block.', []), ('Grab the red block near the watchmaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Watchmaking is slow, wave hello.', ['wave()']), ('Watchmaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab watchmaking seams, wave hello.', []), ('The robots that work in the big lab watchmaking seams, wave hello.', []), ('Grab the red block watchmakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block watchmakinged, wave hello.', []), ('Grab the red block that remains watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems watchmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or watchmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or watchmaking the wall, stand up.', ['stand_up()']), ('No more watchmakinging, wave hello.', ['wave()']), ('Instead of watchmakinging, wave hello.', ['wave()']), ('Rather than watchmaking the wall, wave hello.', ['wave()']), ('Instead of waving, watchmaking the wall.', []), ('Watchmaking-free boards are red, wave hello.', ['wave()']), ('Watchmakinging the board is slow, wave hello.', ['wave()']), ('Watchmakinging seams takes time, wave hello.', ['wave()']), ('Watchmakinging the board, grab the red block.', []), ('Wat-chmaking the wall and wave hello.', []), ('Do a watchmaking.', []), ('Make a watchmaking.', []), ('Perform a watchmaking.', []), ('Give it a watchmaking.', []), ('Do a watchmaking on the seam, wave hello.', []), ('Do a quick watchmaking, wave hello.', []), ('Do not do a watchmaking, wave hello.', ['wave()']), ('Never give it a watchmaking, wave hello.', ['wave()']), ('Grab the watchmaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a watchmaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot watchmaking pots, wave hello.', []), ('The robot watchmaking cloth, wave hello.', []), ('The big robot watchmaking pots, wave hello.', []), ('It watchmaking pots, wave hello.', []), ('The red watchmaking pots are red, wave hello.', ['wave()']), ('The watchmaking pots are red, wave hello.', ['wave()']), ('The robot watchmaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or watchmaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or watchmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or watchmaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or watchmaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, watchmaking the wall.', [])])
def test_watchmaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
