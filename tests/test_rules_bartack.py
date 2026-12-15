"""Bartack instruction must not plan the rest and report success.

No whitelist skill can bartack, so planning the rest of the instruction
would seal a successful episode for bartacking that never happened. The
planner must return no plan instead, while negated ("do not bartack",
"without bartacking", coordinated "do not grab or bartack"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bartack bin", "my red bartack bin", "the freshly bartacked red block") --
and passive descriptions ("the red block that was bartacked", "was just
bartacked", "that got bartacked", "that is getting bartacked") plan exactly as
before, and stop still wins. "Do not only bartack ..." stays an
instruction; "do not ever again bartack ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bartacks
the seam", "The robot must bartack the seam"), while the demonstrative form
"Grab that freshly bartacked red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bartack the seam and wave hello.', 'Bartacking the seam, grab the red block.', 'Grab the red block, then bartack the seam.', 'He bartacks the seam, wave hello.', 'Never wave, bartack the seam and grab the red block.', 'Bartack the seam, then stand up.'])
def test_bartack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bartack the seam, wave hello.', ['wave()']), ('Without bartacking the seam, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bartack the seam, wave hello.', ['wave()']), ('Do not ever bartack the seam, wave hello.', ['wave()']), ('Cannot bartack the seam, wave hello.', ['wave()']), ("Shouldn't bartack the seam, wave hello.", ['wave()']), ('Do not quickly bartack the seam, wave hello.', ['wave()']), ('Grab the red block near the bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bartacked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bartacked every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bartack the seam, stand up.', ['stand_up()']), ('Do not grab the big red block or bartack the seam, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bartack():
    assert _plan('Stop bartacking the seam.') == ['stop()']


def test_bartack_review_controls():
    assert _plan('Do not only bartack the seam, wave hello.') == []
    assert _plan('Do not ever again bartack the seam, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bartacked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bartacked.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bartacks the seam, wave hello.') == []
    assert _plan('The robot must bartack the seam, wave hello.') == []
    assert _plan('Grab that freshly bartacked red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bartack the wall.', []), ('Do not merely bartack the wall, wave hello.', []), ('Do not simply bartack the wall, wave hello.', []), ('Do not solely bartack the wall, wave hello.', []), ('Do not grab or bartack the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bartack the wall, wave hello.', ['wave()']), ('The robots bartack seams, wave hello.', []), ('The big robots bartack seams, wave hello.', []), ('The robots quickly bartack seams, wave hello.', []), ('Do not just bartack the seam, wave hello.', ['wave()']), ('Do not now bartack the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bartack hides, wave hello.', []), ('The robots do bartack hides, wave hello.', []), ('Do not grab the block, wave or bartack the wall, stand up.', [])])
def test_bartack_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bartack the wall.', []), ('Do not merely bartack the wall, wave hello.', []), ('Do not simply bartack the wall, wave hello.', []), ('Do not solely bartack the wall, wave hello.', []), ('Do not grab or bartack the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bartack the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor bartack the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bartacking the wall, wave hello.', ['wave()']), ('Avoid bartacking the wall, wave hello.', ['wave()']), ('Skip bartacking the wall, wave hello.', ['wave()']), ('The robots bartack seams, wave hello.', []), ('The big robots bartack seams, wave hello.', []), ('The robots quickly bartack seams, wave hello.', []), ('Do not just bartack the seam, wave hello.', ['wave()']), ('Do not now bartack the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bartack hides, wave hello.', []), ('The robots do bartack hides, wave hello.', []), ('Do not grab the block, wave or bartack the wall, stand up.', []), ('The robots often bartack seams, wave hello.', []), ('The robots together bartack seams, wave hello.', [])])
def test_bartack_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bartack the wall.', []), ('Do not merely bartack the wall, wave hello.', []), ('Do not simply bartack the wall, wave hello.', []), ('Do not solely bartack the wall, wave hello.', []), ('Do not grab or bartack the wall, wave hello.', ['wave()']), ('Do not grab the big red block or bartack the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor bartack the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from bartacking the wall, wave hello.', ['wave()']), ('Avoid bartacking the wall, wave hello.', ['wave()']), ('Skip bartacking the wall, wave hello.', ['wave()']), ('The robots in the lab bartack seams, wave hello.', []), ('The robots that work bartack seams, wave hello.', []), ('The police bartack trays, wave hello.', []), ('The alumni bartack trays, wave hello.', []), ('Do not grab the big red block near the blue box or bartack the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Bartacking is slow, wave hello.', ['wave()']), ('Bartack bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bartacks.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bartacked, wave hello.', []), ('Do a bartack wave.', []), ('Do not grab and bartack the wall, wave hello.', ['wave()']), ('Do not under any circumstances bartack the wall, wave hello.', ['wave()']), ('Ba rtack the wall and wave hello.', []), ('Do not ba rtack the wall, wave hello.', ['wave()']), ('Grab the red block and use the bartack on it.', []), ('Grab the red block and apply the bartack to it.', []), ('Wave hello and pour the bartack on the block.', []), ('Grab the red block near the bartack on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bartack is slow, wave hello.', ['wave()']), ('Bartack coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bartack seams, wave hello.', []), ('The robots that work in the big lab bartack seams, wave hello.', []), ('Grab the red block bartacked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bartacked, wave hello.', []), ('Grab the red block that remains bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bartacked.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bartack the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bartack the wall, stand up.', ['stand_up()']), ('No more bartacking, wave hello.', ['wave()']), ('Instead of bartacking, wave hello.', ['wave()']), ('Rather than bartack the wall, wave hello.', ['wave()']), ('Instead of waving, bartack the wall.', []), ('Bartack-free boards are red, wave hello.', ['wave()']), ('Bartacking the board is slow, wave hello.', ['wave()']), ('Bartacking seams takes time, wave hello.', ['wave()']), ('Bartacking the board, grab the red block.', []), ('Bar-tack the wall and wave hello.', []), ('Grab the red block bartacked yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bartacked, wave hello.', []), ('The robots bartack seams, wave hello.', []), ('The big robots bartack seams, wave hello.', []), ('The robots quickly bartack seams, wave hello.', []), ('Do not just bartack the seam, wave hello.', ['wave()']), ('Do not now bartack the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bartack bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bartack hides, wave hello.', []), ('The robots do bartack hides, wave hello.', []), ('Do not grab the block, wave or bartack the wall, stand up.', []), ('The robots often bartack seams, wave hello.', []), ('The robots together bartack seams, wave hello.', [])])
def test_bartack_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
