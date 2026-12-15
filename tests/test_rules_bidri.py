"""Bidri instruction must not plan the rest and report success.

No whitelist skill can bidri, so planning the rest of the instruction
would seal a successful episode for bidriing that never happened. The
planner must return no plan instead, while negated ("do not bidri",
"without bidriing", coordinated "do not grab or bidri"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old bidri bin", "my red bidri bin", "the freshly bidried red block") --
and passive descriptions ("the red block that was bidried", "was just
bidried", "that got bidried", "that is getting bidried") plan exactly as
before, and stop still wins. "Do not only bidri ..." stays an
instruction; "do not ever again bidri ..." does not. The noun
exemption never covers a subject verb phrase ("The robot bidris
the vase", "The robot must bidri the vase"), while the demonstrative form
"Grab that freshly bidried red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bidri the vase and wave hello.', 'Bidriing the vase, grab the red block.', 'Grab the red block, then bidri the vase.', 'He bidris the vase, wave hello.', 'Never wave, bidri the vase and grab the red block.', 'Bidri the vase, then stand up.'])
def test_bidri_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bidri the vase, wave hello.', ['wave()']), ('Without bidriing the vase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bidri the vase, wave hello.', ['wave()']), ('Do not ever bidri the vase, wave hello.', ['wave()']), ('Cannot bidri the vase, wave hello.', ['wave()']), ("Shouldn't bidri the vase, wave hello.", ['wave()']), ('Do not quickly bidri the vase, wave hello.', ['wave()']), ('Grab the red block near the bidri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red bidri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly bidried red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old bidri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red bidri bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets bidried every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or bidri the vase, stand up.', ['stand_up()']), ('Do not grab the big red block or bidri the vase, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bidri():
    assert _plan('Stop bidriing the vase.') == ['stop()']


def test_bidri_review_controls():
    assert _plan('Do not only bidri the vase, wave hello.') == []
    assert _plan('Do not ever again bidri the vase, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now bidried.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just bidried.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot bidris the vase, wave hello.') == []
    assert _plan('The robot must bidri the vase, wave hello.') == []
    assert _plan('Grab that freshly bidried red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or bidri the wall.', []), ('Do not merely bidri the wall, wave hello.', []), ('Do not simply bidri the wall, wave hello.', []), ('Do not solely bidri the wall, wave hello.', []), ('Grab the red block, neither wave nor bidri the wall.', ['wave()']), ('Refrain from bidriing the wall, wave hello.', ['wave()']), ('Avoid bidriing the wall, wave hello.', ['wave()']), ('Skip bidriing the wall, wave hello.', ['wave()']), ('The robots in the lab bidri seams, wave hello.', []), ('The robots that work bidri seams, wave hello.', []), ('The police bidri trays, wave hello.', []), ('The alumni bidri trays, wave hello.', []), ('Do not grab the big red block near the blue box or bidri the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Bidriing is slow, wave hello.', ['wave()']), ('Bidri bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots bidri seams, wave hello.', []), ('The big robots bidri seams, wave hello.', []), ('The robots quickly bidri seams, wave hello.', []), ('Do not just bidri the seam, wave hello.', ['wave()']), ('Do not now bidri the seam, wave hello.', ['wave()']), ('Grab the red block near the glass bidri bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children bidri hides, wave hello.', []), ('The robots do bidri hides, wave hello.', []), ('Do not grab the block, wave or bidri the wall, stand up.', []), ('The robots often bidri seams, wave hello.', []), ('The robots together bidri seams, wave hello.', []), ('Grab the red block near the bidris.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining bidried, wave hello.', []), ('Do a bidri wave.', []), ('Do not grab and bidri the wall, wave hello.', ['wave()']), ('Do not under any circumstances bidri the wall, wave hello.', ['wave()']), ('Bi dri the wall and wave hello.', []), ('Do not bi dri the wall, wave hello.', ['wave()']), ('Grab the red block and use the bidri on it.', []), ('Grab the red block and apply the bidri to it.', []), ('Wave hello and pour the bidri on the block.', []), ('Grab the red block near the bidri on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Bidri is slow, wave hello.', ['wave()']), ('Bidri coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab bidri seams, wave hello.', []), ('The robots that work in the big lab bidri seams, wave hello.', []), ('Grab the red block bidried yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block bidried, wave hello.', []), ('Grab the red block that remains bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems bidried.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or bidri the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or bidri the wall, stand up.', ['stand_up()']), ('No more bidriing, wave hello.', ['wave()']), ('Instead of bidriing, wave hello.', ['wave()']), ('Rather than bidri the wall, wave hello.', ['wave()']), ('Instead of waving, bidri the wall.', []), ('Bidri-free boards are red, wave hello.', ['wave()']), ('Bidriing the board is slow, wave hello.', ['wave()']), ('Bidriing seams takes time, wave hello.', ['wave()']), ('Bidriing the board, grab the red block.', []), ('Bid-ri the wall and wave hello.', []), ('Do a bidri.', []), ('Make a bidri.', []), ('Perform a bidri.', []), ('Give it a bidri.', []), ('Do a bidri on the seam, wave hello.', []), ('Do a quick bidri, wave hello.', []), ('Do not do a bidri, wave hello.', ['wave()']), ('Never give it a bidri, wave hello.', ['wave()']), ('Grab the bidri bin.', ['walk_toward(target=box)', 'grab()']), ('Make a bidri bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot bidri pots, wave hello.', []), ('The robot bidri cloth, wave hello.', []), ('The big robot bidri pots, wave hello.', []), ('It bidri pots, wave hello.', []), ('The red bidri pots are red, wave hello.', ['wave()']), ('The bidri pots are red, wave hello.', ['wave()']), ('The robot bidri bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or bidri the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or bidri the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or bidri the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or bidri the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, bidri the wall.', [])])
def test_bidri_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
