"""Clockmaking instruction must not plan the rest and report success.

No whitelist skill can clockmaking, so planning the rest of the instruction
would seal a successful episode for clockmakinging that never happened. The
planner must return no plan instead, while negated ("do not clockmaking",
"without clockmakinging", coordinated "do not grab or clockmaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old clockmaking bin", "my red clockmaking bin", "the freshly clockmakinged red block") --
and passive descriptions ("the red block that was clockmakinged", "was just
clockmakinged", "that got clockmakinged", "that is getting clockmakinged") plan exactly as
before, and stop still wins. "Do not only clockmaking ..." stays an
instruction; "do not ever again clockmaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot clockmakings
the clock", "The robot must clockmaking the clock"), while the demonstrative form
"Grab that freshly clockmakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Clockmaking the clock and wave hello.', 'Clockmakinging the clock, grab the red block.', 'Grab the red block, then clockmaking the clock.', 'He clockmakings the clock, wave hello.', 'Never wave, clockmaking the clock and grab the red block.', 'Clockmaking the clock, then stand up.'])
def test_clockmaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not clockmaking the clock, wave hello.', ['wave()']), ('Without clockmakinging the clock, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never clockmaking the clock, wave hello.', ['wave()']), ('Do not ever clockmaking the clock, wave hello.', ['wave()']), ('Cannot clockmaking the clock, wave hello.', ['wave()']), ("Shouldn't clockmaking the clock, wave hello.", ['wave()']), ('Do not quickly clockmaking the clock, wave hello.', ['wave()']), ('Grab the red block near the clockmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red clockmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly clockmakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old clockmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red clockmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets clockmakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or clockmaking the clock, stand up.', ['stand_up()']), ('Do not grab the big red block or clockmaking the clock, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_clockmaking():
    assert _plan('Stop clockmakinging the clock.') == ['stop()']


def test_clockmaking_review_controls():
    assert _plan('Do not only clockmaking the clock, wave hello.') == []
    assert _plan('Do not ever again clockmaking the clock, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now clockmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just clockmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot clockmakings the clock, wave hello.') == []
    assert _plan('The robot must clockmaking the clock, wave hello.') == []
    assert _plan('Grab that freshly clockmakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or clockmaking the wall.', []), ('Do not merely clockmaking the wall, wave hello.', []), ('Do not simply clockmaking the wall, wave hello.', []), ('Do not solely clockmaking the wall, wave hello.', []), ('Grab the red block, neither wave nor clockmaking the wall.', ['wave()']), ('Refrain from clockmakinging the wall, wave hello.', ['wave()']), ('Avoid clockmakinging the wall, wave hello.', ['wave()']), ('Skip clockmakinging the wall, wave hello.', ['wave()']), ('The robots in the lab clockmaking seams, wave hello.', []), ('The robots that work clockmaking seams, wave hello.', []), ('The police clockmaking trays, wave hello.', []), ('The alumni clockmaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or clockmaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Clockmakinging is slow, wave hello.', ['wave()']), ('Clockmaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots clockmaking seams, wave hello.', []), ('The big robots clockmaking seams, wave hello.', []), ('The robots quickly clockmaking seams, wave hello.', []), ('Do not just clockmaking the seam, wave hello.', ['wave()']), ('Do not now clockmaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass clockmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children clockmaking hides, wave hello.', []), ('The robots do clockmaking hides, wave hello.', []), ('Do not grab the block, wave or clockmaking the wall, stand up.', []), ('The robots often clockmaking seams, wave hello.', []), ('The robots together clockmaking seams, wave hello.', []), ('Grab the red block near the clockmakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining clockmakinged, wave hello.', []), ('Do a clockmaking wave.', []), ('Do not grab and clockmaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances clockmaking the wall, wave hello.', ['wave()']), ('Cl ockmaking the wall and wave hello.', []), ('Do not cl ockmaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the clockmaking on it.', []), ('Grab the red block and apply the clockmaking to it.', []), ('Wave hello and pour the clockmaking on the block.', []), ('Grab the red block near the clockmaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Clockmaking is slow, wave hello.', ['wave()']), ('Clockmaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab clockmaking seams, wave hello.', []), ('The robots that work in the big lab clockmaking seams, wave hello.', []), ('Grab the red block clockmakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block clockmakinged, wave hello.', []), ('Grab the red block that remains clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems clockmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or clockmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or clockmaking the wall, stand up.', ['stand_up()']), ('No more clockmakinging, wave hello.', ['wave()']), ('Instead of clockmakinging, wave hello.', ['wave()']), ('Rather than clockmaking the wall, wave hello.', ['wave()']), ('Instead of waving, clockmaking the wall.', []), ('Clockmaking-free boards are red, wave hello.', ['wave()']), ('Clockmakinging the board is slow, wave hello.', ['wave()']), ('Clockmakinging seams takes time, wave hello.', ['wave()']), ('Clockmakinging the board, grab the red block.', []), ('Clo-ckmaking the wall and wave hello.', []), ('Do a clockmaking.', []), ('Make a clockmaking.', []), ('Perform a clockmaking.', []), ('Give it a clockmaking.', []), ('Do a clockmaking on the seam, wave hello.', []), ('Do a quick clockmaking, wave hello.', []), ('Do not do a clockmaking, wave hello.', ['wave()']), ('Never give it a clockmaking, wave hello.', ['wave()']), ('Grab the clockmaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a clockmaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot clockmaking pots, wave hello.', []), ('The robot clockmaking cloth, wave hello.', []), ('The big robot clockmaking pots, wave hello.', []), ('It clockmaking pots, wave hello.', []), ('The red clockmaking pots are red, wave hello.', ['wave()']), ('The clockmaking pots are red, wave hello.', ['wave()']), ('The robot clockmaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or clockmaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or clockmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or clockmaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or clockmaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, clockmaking the wall.', [])])
def test_clockmaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
