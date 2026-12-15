"""Crepe instruction must not plan the rest and report success.

No whitelist skill can crepe, so planning the rest of the instruction
would seal a successful episode for creping that never happened. The
planner must return no plan instead, while negated ("do not crepe",
"without creping", coordinated "do not grab or crepe"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old crepe bin", "my red crepe bin", "the freshly creped red block") --
and passive descriptions ("the red block that was creped", "was just
creped", "that got creped", "that is getting creped") plan exactly as
before, and stop still wins. "Do not only crepe ..." stays an
instruction; "do not ever again crepe ..." does not. The noun
exemption never covers a subject verb phrase ("The robot crepes
the paper", "The robot must crepe the paper"), while the demonstrative form
"Grab that freshly creped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crepe the paper and wave hello.', 'Creping the paper, grab the red block.', 'Grab the red block, then crepe the paper.', 'He crepes the paper, wave hello.', 'Never wave, crepe the paper and grab the red block.', 'Crepe the paper, then stand up.'])
def test_crepe_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crepe the paper, wave hello.', ['wave()']), ('Without creping the paper, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crepe the paper, wave hello.', ['wave()']), ('Do not ever crepe the paper, wave hello.', ['wave()']), ('Cannot crepe the paper, wave hello.', ['wave()']), ("Shouldn't crepe the paper, wave hello.", ['wave()']), ('Do not quickly crepe the paper, wave hello.', ['wave()']), ('Grab the red block near the crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly creped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was creped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly creped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got creped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets creped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting creped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or crepe the paper, stand up.', ['stand_up()']), ('Do not grab the big red block or crepe the paper, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crepe():
    assert _plan('Stop creping the paper.') == ['stop()']


def test_crepe_review_controls():
    assert _plan('Do not only crepe the paper, wave hello.') == []
    assert _plan('Do not ever again crepe the paper, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now creped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just creped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot crepes the paper, wave hello.') == []
    assert _plan('The robot must crepe the paper, wave hello.') == []
    assert _plan('Grab that freshly creped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crepe the wall.', []), ('Do not merely crepe the wall, wave hello.', []), ('Do not simply crepe the wall, wave hello.', []), ('Do not solely crepe the wall, wave hello.', []), ('Do not grab or crepe the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crepe the wall, wave hello.', ['wave()']), ('The robots crepe seams, wave hello.', []), ('The big robots crepe seams, wave hello.', []), ('The robots quickly crepe seams, wave hello.', []), ('Do not just crepe the seam, wave hello.', ['wave()']), ('Do not now crepe the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children crepe hides, wave hello.', []), ('The robots do crepe hides, wave hello.', []), ('Do not grab the block, wave or crepe the wall, stand up.', [])])
def test_crepe_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crepe the wall.', []), ('Do not merely crepe the wall, wave hello.', []), ('Do not simply crepe the wall, wave hello.', []), ('Do not solely crepe the wall, wave hello.', []), ('Do not grab or crepe the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crepe the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor crepe the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from creping the wall, wave hello.', ['wave()']), ('Avoid creping the wall, wave hello.', ['wave()']), ('Skip creping the wall, wave hello.', ['wave()']), ('The robots crepe seams, wave hello.', []), ('The big robots crepe seams, wave hello.', []), ('The robots quickly crepe seams, wave hello.', []), ('Do not just crepe the seam, wave hello.', ['wave()']), ('Do not now crepe the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children crepe hides, wave hello.', []), ('The robots do crepe hides, wave hello.', []), ('Do not grab the block, wave or crepe the wall, stand up.', []), ('The robots often crepe seams, wave hello.', []), ('The robots together crepe seams, wave hello.', [])])
def test_crepe_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or crepe the wall.', []), ('Do not merely crepe the wall, wave hello.', []), ('Do not simply crepe the wall, wave hello.', []), ('Do not solely crepe the wall, wave hello.', []), ('Do not grab or crepe the wall, wave hello.', ['wave()']), ('Do not grab the big red block or crepe the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor crepe the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from creping the wall, wave hello.', ['wave()']), ('Avoid creping the wall, wave hello.', ['wave()']), ('Skip creping the wall, wave hello.', ['wave()']), ('The robots in the lab crepe seams, wave hello.', []), ('The robots that work crepe seams, wave hello.', []), ('The police crepe trays, wave hello.', []), ('The alumni crepe trays, wave hello.', []), ('Do not grab the big red block near the blue box or crepe the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly creped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently creped.', ['walk_toward(target=red_block)', 'grab()']), ('Creping is slow, wave hello.', ['wave()']), ('Crepe bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the crepes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining creped, wave hello.', []), ('Do a crepe wave.', []), ('Do not grab and crepe the wall, wave hello.', ['wave()']), ('Do not under any circumstances crepe the wall, wave hello.', ['wave()']), ('Cr epe the wall and wave hello.', []), ('Do not cr epe the wall, wave hello.', ['wave()']), ('Grab the red block and use the crepe on it.', []), ('Grab the red block and apply the crepe to it.', []), ('Wave hello and pour the crepe on the block.', []), ('Grab the red block near the crepe on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Crepe is slow, wave hello.', ['wave()']), ('Crepe coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab crepe seams, wave hello.', []), ('The robots that work in the big lab crepe seams, wave hello.', []), ('Grab the red block creped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block creped, wave hello.', []), ('Grab the red block that remains creped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems creped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or crepe the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or crepe the wall, stand up.', ['stand_up()']), ('No more creping, wave hello.', ['wave()']), ('Instead of creping, wave hello.', ['wave()']), ('Rather than crepe the wall, wave hello.', ['wave()']), ('Instead of waving, crepe the wall.', []), ('Crepe-free boards are red, wave hello.', ['wave()']), ('Creping the board is slow, wave hello.', ['wave()']), ('Creping seams takes time, wave hello.', ['wave()']), ('Creping the board, grab the red block.', []), ('Cre-pe the wall and wave hello.', []), ('Grab the red block creped yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block creped, wave hello.', []), ('The robots crepe seams, wave hello.', []), ('The big robots crepe seams, wave hello.', []), ('The robots quickly crepe seams, wave hello.', []), ('Do not just crepe the seam, wave hello.', ['wave()']), ('Do not now crepe the seam, wave hello.', ['wave()']), ('Grab the red block near the glass crepe bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children crepe hides, wave hello.', []), ('The robots do crepe hides, wave hello.', []), ('Do not grab the block, wave or crepe the wall, stand up.', []), ('The robots often crepe seams, wave hello.', []), ('The robots together crepe seams, wave hello.', [])])
def test_crepe_clause_boundary_and_merely_controls_v2(text, expected):
    assert _plan(text) == expected
