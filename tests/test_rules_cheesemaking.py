"""Cheesemaking instruction must not plan the rest and report success.

No whitelist skill can cheesemaking, so planning the rest of the instruction
would seal a successful episode for cheesemakinging that never happened. The
planner must return no plan instead, while negated ("do not cheesemaking",
"without cheesemakinging", coordinated "do not grab or cheesemaking"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old cheesemaking bin", "my red cheesemaking bin", "the freshly cheesemakinged red block") --
and passive descriptions ("the red block that was cheesemakinged", "was just
cheesemakinged", "that got cheesemakinged", "that is getting cheesemakinged") plan exactly as
before, and stop still wins. "Do not only cheesemaking ..." stays an
instruction; "do not ever again cheesemaking ..." does not. The noun
exemption never covers a subject verb phrase ("The robot cheesemakings
the cheese", "The robot must cheesemaking the cheese"), while the demonstrative form
"Grab that freshly cheesemakinged red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cheesemaking the cheese and wave hello.', 'Cheesemakinging the cheese, grab the red block.', 'Grab the red block, then cheesemaking the cheese.', 'He cheesemakings the cheese, wave hello.', 'Never wave, cheesemaking the cheese and grab the red block.', 'Cheesemaking the cheese, then stand up.'])
def test_cheesemaking_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not cheesemaking the cheese, wave hello.', ['wave()']), ('Without cheesemakinging the cheese, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never cheesemaking the cheese, wave hello.', ['wave()']), ('Do not ever cheesemaking the cheese, wave hello.', ['wave()']), ('Cannot cheesemaking the cheese, wave hello.', ['wave()']), ("Shouldn't cheesemaking the cheese, wave hello.", ['wave()']), ('Do not quickly cheesemaking the cheese, wave hello.', ['wave()']), ('Grab the red block near the cheesemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red cheesemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly cheesemakinged red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old cheesemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red cheesemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets cheesemakinged every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or cheesemaking the cheese, stand up.', ['stand_up()']), ('Do not grab the big red block or cheesemaking the cheese, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cheesemaking():
    assert _plan('Stop cheesemakinging the cheese.') == ['stop()']


def test_cheesemaking_review_controls():
    assert _plan('Do not only cheesemaking the cheese, wave hello.') == []
    assert _plan('Do not ever again cheesemaking the cheese, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now cheesemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just cheesemakinged.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot cheesemakings the cheese, wave hello.') == []
    assert _plan('The robot must cheesemaking the cheese, wave hello.') == []
    assert _plan('Grab that freshly cheesemakinged red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or cheesemaking the wall.', []), ('Do not merely cheesemaking the wall, wave hello.', []), ('Do not simply cheesemaking the wall, wave hello.', []), ('Do not solely cheesemaking the wall, wave hello.', []), ('Grab the red block, neither wave nor cheesemaking the wall.', ['wave()']), ('Refrain from cheesemakinging the wall, wave hello.', ['wave()']), ('Avoid cheesemakinging the wall, wave hello.', ['wave()']), ('Skip cheesemakinging the wall, wave hello.', ['wave()']), ('The robots in the lab cheesemaking seams, wave hello.', []), ('The robots that work cheesemaking seams, wave hello.', []), ('The police cheesemaking trays, wave hello.', []), ('The alumni cheesemaking trays, wave hello.', []), ('Do not grab the big red block near the blue box or cheesemaking the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Cheesemakinging is slow, wave hello.', ['wave()']), ('Cheesemaking bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots cheesemaking seams, wave hello.', []), ('The big robots cheesemaking seams, wave hello.', []), ('The robots quickly cheesemaking seams, wave hello.', []), ('Do not just cheesemaking the seam, wave hello.', ['wave()']), ('Do not now cheesemaking the seam, wave hello.', ['wave()']), ('Grab the red block near the glass cheesemaking bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children cheesemaking hides, wave hello.', []), ('The robots do cheesemaking hides, wave hello.', []), ('Do not grab the block, wave or cheesemaking the wall, stand up.', []), ('The robots often cheesemaking seams, wave hello.', []), ('The robots together cheesemaking seams, wave hello.', []), ('Grab the red block near the cheesemakings.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining cheesemakinged, wave hello.', []), ('Do a cheesemaking wave.', []), ('Do not grab and cheesemaking the wall, wave hello.', ['wave()']), ('Do not under any circumstances cheesemaking the wall, wave hello.', ['wave()']), ('Ch eesemaking the wall and wave hello.', []), ('Do not ch eesemaking the wall, wave hello.', ['wave()']), ('Grab the red block and use the cheesemaking on it.', []), ('Grab the red block and apply the cheesemaking to it.', []), ('Wave hello and pour the cheesemaking on the block.', []), ('Grab the red block near the cheesemaking on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Cheesemaking is slow, wave hello.', ['wave()']), ('Cheesemaking coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab cheesemaking seams, wave hello.', []), ('The robots that work in the big lab cheesemaking seams, wave hello.', []), ('Grab the red block cheesemakinged yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block cheesemakinged, wave hello.', []), ('Grab the red block that remains cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems cheesemakinged.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or cheesemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or cheesemaking the wall, stand up.', ['stand_up()']), ('No more cheesemakinging, wave hello.', ['wave()']), ('Instead of cheesemakinging, wave hello.', ['wave()']), ('Rather than cheesemaking the wall, wave hello.', ['wave()']), ('Instead of waving, cheesemaking the wall.', []), ('Cheesemaking-free boards are red, wave hello.', ['wave()']), ('Cheesemakinging the board is slow, wave hello.', ['wave()']), ('Cheesemakinging seams takes time, wave hello.', ['wave()']), ('Cheesemakinging the board, grab the red block.', []), ('Che-esemaking the wall and wave hello.', []), ('Do a cheesemaking.', []), ('Make a cheesemaking.', []), ('Perform a cheesemaking.', []), ('Give it a cheesemaking.', []), ('Do a cheesemaking on the seam, wave hello.', []), ('Do a quick cheesemaking, wave hello.', []), ('Do not do a cheesemaking, wave hello.', ['wave()']), ('Never give it a cheesemaking, wave hello.', ['wave()']), ('Grab the cheesemaking bin.', ['walk_toward(target=box)', 'grab()']), ('Make a cheesemaking bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot cheesemaking pots, wave hello.', []), ('The robot cheesemaking cloth, wave hello.', []), ('The big robot cheesemaking pots, wave hello.', []), ('It cheesemaking pots, wave hello.', []), ('The red cheesemaking pots are red, wave hello.', ['wave()']), ('The cheesemaking pots are red, wave hello.', ['wave()']), ('The robot cheesemaking bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or cheesemaking the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or cheesemaking the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or cheesemaking the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or cheesemaking the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, cheesemaking the wall.', [])])
def test_cheesemaking_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
