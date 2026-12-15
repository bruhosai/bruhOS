"""Chipbud instruction must not plan the rest and report success.

No whitelist skill can chipbud, so planning the rest of the instruction
would seal a successful episode for chipbudding that never happened. The
planner must return no plan instead, while negated ("do not chipbud",
"without chipbudding", coordinated "do not grab or chipbud"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chipbud bin", "my red chipbud bin", "the freshly chipbudded red block") --
and passive descriptions ("the red block that was chipbudded", "was just
chipbudded", "that got chipbudded", "that is getting chipbudded") plan exactly as
before, and stop still wins. "Do not only chipbud ..." stays an
instruction; "do not ever again chipbud ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chipbuds
the branch", "The robot must chipbud the branch"), while the demonstrative form
"Grab that freshly chipbudded red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chipbud the branch and wave hello.', 'Chipbudding the branch, grab the red block.', 'Grab the red block, then chipbud the branch.', 'He chipbuds the branch, wave hello.', 'Never wave, chipbud the branch and grab the red block.', 'Chipbud the branch, then stand up.'])
def test_chipbud_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chipbud the branch, wave hello.', ['wave()']), ('Without chipbudding the branch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chipbud the branch, wave hello.', ['wave()']), ('Do not ever chipbud the branch, wave hello.', ['wave()']), ('Cannot chipbud the branch, wave hello.', ['wave()']), ("Shouldn't chipbud the branch, wave hello.", ['wave()']), ('Do not quickly chipbud the branch, wave hello.', ['wave()']), ('Grab the red block near the chipbud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chipbud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chipbudded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chipbud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chipbud bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chipbudded every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chipbud the branch, stand up.', ['stand_up()']), ('Do not grab the big red block or chipbud the branch, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chipbud():
    assert _plan('Stop chipbudding the branch.') == ['stop()']


def test_chipbud_review_controls():
    assert _plan('Do not only chipbud the branch, wave hello.') == []
    assert _plan('Do not ever again chipbud the branch, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chipbudded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chipbudded.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chipbuds the branch, wave hello.') == []
    assert _plan('The robot must chipbud the branch, wave hello.') == []
    assert _plan('Grab that freshly chipbudded red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chipbud the wall.', []), ('Do not merely chipbud the wall, wave hello.', []), ('Do not simply chipbud the wall, wave hello.', []), ('Do not solely chipbud the wall, wave hello.', []), ('Grab the red block, neither wave nor chipbud the wall.', ['wave()']), ('Refrain from chipbudding the wall, wave hello.', ['wave()']), ('Avoid chipbudding the wall, wave hello.', ['wave()']), ('Skip chipbudding the wall, wave hello.', ['wave()']), ('The robots in the lab chipbud seams, wave hello.', []), ('The robots that work chipbud seams, wave hello.', []), ('The police chipbud trays, wave hello.', []), ('The alumni chipbud trays, wave hello.', []), ('Do not grab the big red block near the blue box or chipbud the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Chipbudding is slow, wave hello.', ['wave()']), ('Chipbud bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots chipbud seams, wave hello.', []), ('The big robots chipbud seams, wave hello.', []), ('The robots quickly chipbud seams, wave hello.', []), ('Do not just chipbud the seam, wave hello.', ['wave()']), ('Do not now chipbud the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chipbud bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chipbud hides, wave hello.', []), ('The robots do chipbud hides, wave hello.', []), ('Do not grab the block, wave or chipbud the wall, stand up.', []), ('The robots often chipbud seams, wave hello.', []), ('The robots together chipbud seams, wave hello.', []), ('Grab the red block near the chipbuds.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining chipbudded, wave hello.', []), ('Do a chipbud wave.', []), ('Do not grab and chipbud the wall, wave hello.', ['wave()']), ('Do not under any circumstances chipbud the wall, wave hello.', ['wave()']), ('Ch ipbud the wall and wave hello.', []), ('Do not ch ipbud the wall, wave hello.', ['wave()']), ('Grab the red block and use the chipbud on it.', []), ('Grab the red block and apply the chipbud to it.', []), ('Wave hello and pour the chipbud on the block.', []), ('Grab the red block near the chipbud on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Chipbud is slow, wave hello.', ['wave()']), ('Chipbud coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab chipbud seams, wave hello.', []), ('The robots that work in the big lab chipbud seams, wave hello.', []), ('Grab the red block chipbudded yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block chipbudded, wave hello.', []), ('Grab the red block that remains chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems chipbudded.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or chipbud the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or chipbud the wall, stand up.', ['stand_up()']), ('No more chipbudding, wave hello.', ['wave()']), ('Instead of chipbudding, wave hello.', ['wave()']), ('Rather than chipbud the wall, wave hello.', ['wave()']), ('Instead of waving, chipbud the wall.', []), ('Chipbud-free boards are red, wave hello.', ['wave()']), ('Chipbudding the board is slow, wave hello.', ['wave()']), ('Chipbudding seams takes time, wave hello.', ['wave()']), ('Chipbudding the board, grab the red block.', []), ('Chi-pbud the wall and wave hello.', [])])
def test_chipbud_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
