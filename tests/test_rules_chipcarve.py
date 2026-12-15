"""Chipcarve instruction must not plan the rest and report success.

No whitelist skill can chipcarve, so planning the rest of the instruction
would seal a successful episode for chipcarving that never happened. The
planner must return no plan instead, while negated ("do not chipcarve",
"without chipcarving", coordinated "do not grab or chipcarve"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chipcarve bin", "my red chipcarve bin", "the freshly chipcarved red block") --
and passive descriptions ("the red block that was chipcarved", "was just
chipcarved", "that got chipcarved", "that is getting chipcarved") plan exactly as
before, and stop still wins. "Do not only chipcarve ..." stays an
instruction; "do not ever again chipcarve ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chipcarves
the board", "The robot must chipcarve the board"), while the demonstrative form
"Grab that freshly chipcarved red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chipcarve the board and wave hello.', 'Chipcarving the board, grab the red block.', 'Grab the red block, then chipcarve the board.', 'He chipcarves the board, wave hello.', 'Never wave, chipcarve the board and grab the red block.', 'Chipcarve the board, then stand up.'])
def test_chipcarve_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chipcarve the board, wave hello.', ['wave()']), ('Without chipcarving the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chipcarve the board, wave hello.', ['wave()']), ('Do not ever chipcarve the board, wave hello.', ['wave()']), ('Cannot chipcarve the board, wave hello.', ['wave()']), ("Shouldn't chipcarve the board, wave hello.", ['wave()']), ('Do not quickly chipcarve the board, wave hello.', ['wave()']), ('Grab the red block near the chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chipcarved red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chipcarved every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chipcarve the board, stand up.', ['stand_up()']), ('Do not grab the big red block or chipcarve the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chipcarve():
    assert _plan('Stop chipcarving the board.') == ['stop()']


def test_chipcarve_review_controls():
    assert _plan('Do not only chipcarve the board, wave hello.') == []
    assert _plan('Do not ever again chipcarve the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chipcarved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chipcarved.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chipcarves the board, wave hello.') == []
    assert _plan('The robot must chipcarve the board, wave hello.') == []
    assert _plan('Grab that freshly chipcarved red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chipcarve the wall.', []), ('Do not merely chipcarve the wall, wave hello.', []), ('Do not simply chipcarve the wall, wave hello.', []), ('Do not solely chipcarve the wall, wave hello.', []), ('Grab the red block, neither wave nor chipcarve the wall.', ['wave()']), ('Refrain from chipcarving the wall, wave hello.', ['wave()']), ('Avoid chipcarving the wall, wave hello.', ['wave()']), ('Skip chipcarving the wall, wave hello.', ['wave()']), ('The robots in the lab chipcarve seams, wave hello.', []), ('The robots that work chipcarve seams, wave hello.', []), ('The police chipcarve trays, wave hello.', []), ('The alumni chipcarve trays, wave hello.', []), ('Do not grab the big red block near the blue box or chipcarve the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Chipcarving is slow, wave hello.', ['wave()']), ('Chipcarve bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots chipcarve seams, wave hello.', []), ('The big robots chipcarve seams, wave hello.', []), ('The robots quickly chipcarve seams, wave hello.', []), ('Do not just chipcarve the seam, wave hello.', ['wave()']), ('Do not now chipcarve the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chipcarve hides, wave hello.', []), ('The robots do chipcarve hides, wave hello.', []), ('Do not grab the block, wave or chipcarve the wall, stand up.', []), ('The robots often chipcarve seams, wave hello.', []), ('The robots together chipcarve seams, wave hello.', [])])
def test_chipcarve_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chipcarve the wall.', []), ('Do not merely chipcarve the wall, wave hello.', []), ('Do not simply chipcarve the wall, wave hello.', []), ('Do not solely chipcarve the wall, wave hello.', []), ('Do not grab or chipcarve the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chipcarve the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chipcarve the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chipcarving the wall, wave hello.', ['wave()']), ('Avoid chipcarving the wall, wave hello.', ['wave()']), ('Skip chipcarving the wall, wave hello.', ['wave()']), ('The robots in the lab chipcarve seams, wave hello.', []), ('The robots that work chipcarve seams, wave hello.', []), ('The police chipcarve trays, wave hello.', []), ('The alumni chipcarve trays, wave hello.', []), ('Do not grab the big red block near the blue box or chipcarve the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Chipcarving is slow, wave hello.', ['wave()']), ('Chipcarve bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the chipcarves.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining chipcarved, wave hello.', []), ('Do a chipcarve wave.', []), ('Do not grab and chipcarve the wall, wave hello.', ['wave()']), ('Do not under any circumstances chipcarve the wall, wave hello.', ['wave()']), ('Ch ipcarve the wall and wave hello.', []), ('Do not ch ipcarve the wall, wave hello.', ['wave()']), ('Grab the red block and use the chipcarve on it.', []), ('Grab the red block and apply the chipcarve to it.', []), ('Wave hello and pour the chipcarve on the block.', []), ('Grab the red block near the chipcarve on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Chipcarve is slow, wave hello.', ['wave()']), ('Chipcarve coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab chipcarve seams, wave hello.', []), ('The robots that work in the big lab chipcarve seams, wave hello.', []), ('Grab the red block chipcarved yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block chipcarved, wave hello.', []), ('Grab the red block that remains chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems chipcarved.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or chipcarve the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or chipcarve the wall, stand up.', ['stand_up()']), ('No more chipcarving, wave hello.', ['wave()']), ('Instead of chipcarving, wave hello.', ['wave()']), ('Rather than chipcarve the wall, wave hello.', ['wave()']), ('Instead of waving, chipcarve the wall.', []), ('Chipcarve-free boards are red, wave hello.', ['wave()']), ('Chipcarving the board is slow, wave hello.', ['wave()']), ('Chipcarving seams takes time, wave hello.', ['wave()']), ('Chipcarving the board, grab the red block.', []), ('Chi-pcarve the wall and wave hello.', []), ('Grab the red block chipcarved yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block chipcarved, wave hello.', []), ('The robots chipcarve seams, wave hello.', []), ('The big robots chipcarve seams, wave hello.', []), ('The robots quickly chipcarve seams, wave hello.', []), ('Do not just chipcarve the seam, wave hello.', ['wave()']), ('Do not now chipcarve the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chipcarve bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chipcarve hides, wave hello.', []), ('The robots do chipcarve hides, wave hello.', []), ('Do not grab the block, wave or chipcarve the wall, stand up.', []), ('The robots often chipcarve seams, wave hello.', []), ('The robots together chipcarve seams, wave hello.', [])])
def test_chipcarve_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
