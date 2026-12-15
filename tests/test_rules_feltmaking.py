"""Feltmaking instruction must not plan the rest and report success.

No whitelist skill can feltmaking, so planning the rest of the instruction
would seal a successful episode for feltmakinging that never happened. The
planner must return no plan instead, while negated ("do not feltmaking",
"without feltmakinging", coordinated "do not grab or feltmaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old feltmaking bin", "my red feltmaking bin", "the freshly feltmakinged red block") --
and passive descriptions ("the red block that was feltmakinged", "was just
feltmakinged", "that got feltmakinged", "that is getting feltmakinged") plan exactly as
before, and stop still wins. "Do not only feltmaking ..." stays an
instruction; "do not ever again feltmaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot feltmakings
the mat", "The robot must feltmaking the mat"), while the demonstrative form
"Grab that freshly feltmakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Feltmaking the mat and wave hello.', 'Feltmakinging the mat, grab the red block.', 'Grab the red block, then feltmaking the mat.', 'He feltmakings the mat, wave hello.', 'Never wave, feltmaking the mat and grab the red block.', 'Feltmaking the mat, then stand up.'])
def test_feltmaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not feltmaking the mat, wave hello.', ['wave()']), ('Without feltmakinging the mat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never feltmaking the mat, wave hello.', ['wave()']), ('Do not ever feltmaking the mat, wave hello.', ['wave()']), ('Cannot feltmaking the mat, wave hello.', ['wave()']), ("Shouldn't feltmaking the mat, wave hello.", ['wave()']), ('Do not quickly feltmaking the mat, wave hello.', ['wave()']), ('Grab the red block near the feltmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red feltmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly feltmakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old feltmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red feltmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets feltmakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or feltmaking the mat, stand up.', ['stand_up()']), ('Do not grab the big red block or feltmaking the mat, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_feltmaking():
    assert _plan('Stop feltmakinging the mat.') == ['stop()']


def test_feltmaking_review_controls():
    assert _plan('Do not only feltmaking the mat, wave hello.') == []
    assert _plan('Do not ever again feltmaking the mat, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now feltmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just feltmakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot feltmakings the mat, wave hello.') == []
    assert _plan('The robot must feltmaking the mat, wave hello.') == []
    assert _plan('Grab that freshly feltmakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or feltmaking the wall.', []), ('Do not merely feltmaking the wall, wave hello.', []), ('Do not simply feltmaking the wall, wave hello.', []), ('Do not solely feltmaking the wall, wave hello.', []), ('Grab the red block, neither wave nor feltmaking the wall.', ['wave()']), ('Refrain from feltmakinging the wall, wave hello.', ['wave()']), ('Avoid feltmakinging the wall, wave hello.', ['wave()']), ('Skip feltmakinging the wall, wave hello.', ['wave()']), ('The robots in the lab feltmaking seams, wave hello.', []), ('The robots that work feltmaking seams, wave hello.', []), ('The police feltmaking trays, wave hello.', []), ('The alumni feltmaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or feltmaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Feltmakinging is slow, wave hello.', ['wave()']), ('Feltmaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots feltmaking seams, wave hello.', []), ('The big robots feltmaking seams, wave hello.', []), ('The robots quickly feltmaking seams, wave hello.', []), ('Do not just feltmaking the seam, wave hello.', ['wave()']), ('Do not now feltmaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass feltmaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children feltmaking hides, wave hello.', []), ('The robots do feltmaking hides, wave hello.', []), ('Do not grab the block, wave or feltmaking the wall, stand up.', []), ('The robots often feltmaking seams, wave hello.', []), ('The robots together feltmaking seams, wave hello.', []), ('Grab the red block near the feltmakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining feltmakinged, wave hello.', []), ('Do a feltmaking wave.', []), ('Do not grab and feltmaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances feltmaking the wall, wave hello.', ['wave()']), ('Fe ltmaking the wall and wave hello.', []), ('Do not fe ltmaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the feltmaking on it.', []), ('Grab the red block and apply the feltmaking to it.', []), ('Wave hello and pour the feltmaking on the block.', []), ('Grab the red block near the feltmaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Feltmaking is slow, wave hello.', ['wave()']), ('Feltmaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab feltmaking seams, wave hello.', []), ('The robots that work in the big lab feltmaking seams, wave hello.', []), ('Grab the red block feltmakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block feltmakinged, wave hello.', []), ('Grab the red block that remains feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems feltmakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or feltmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or feltmaking the wall, stand up.', ['stand_up()']), ('No more feltmakinging, wave hello.', ['wave()']), ('Instead of feltmakinging, wave hello.', ['wave()']), ('Rather than feltmaking the wall, wave hello.', ['wave()']), ('Instead of waving, feltmaking the wall.', []), ('Feltmaking-free boards are red, wave hello.', ['wave()']), ('Feltmakinging the board is slow, wave hello.', ['wave()']), ('Feltmakinging seams takes time, wave hello.', ['wave()']), ('Feltmakinging the board, grab the red block.', []), ('Fel-tmaking the wall and wave hello.', []), ('Do a feltmaking.', []), ('Make a feltmaking.', []), ('Perform a feltmaking.', []), ('Give it a feltmaking.', []), ('Do a feltmaking on the seam, wave hello.', []), ('Do a quick feltmaking, wave hello.', []), ('Do not do a feltmaking, wave hello.', ['wave()']), ('Never give it a feltmaking, wave hello.', ['wave()']), ('Grab the feltmaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a feltmaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot feltmaking pots, wave hello.', []), ('The robot feltmaking cloth, wave hello.', []), ('The big robot feltmaking pots, wave hello.', []), ('It feltmaking pots, wave hello.', []), ('The red feltmaking pots are red, wave hello.', ['wave()']), ('The feltmaking pots are red, wave hello.', ['wave()']), ('The robot feltmaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or feltmaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or feltmaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or feltmaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or feltmaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, feltmaking the wall.', [])])
def test_feltmaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
