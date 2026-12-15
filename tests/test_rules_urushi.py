"""Urushi instruction must not plan the rest and report success.

No whitelist skill can urushi, so planning the rest of the instruction
would seal a successful episode for urushiing that never happened. The
planner must return no plan instead, while negated ("do not urushi",
"without urushiing", coordinated "do not grab or urushi"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old urushi bin", "my red urushi bin", "the freshly urushied red block") --
and passive descriptions ("the red block that was urushied", "was just
urushied", "that got urushied", "that is getting urushied") plan exactly as
before, and stop still wins. "Do not only urushi ..." stays an
instruction; "do not ever again urushi ..." does not. The noun
exemption never covers a subject verb phrase ("The robot urushis
the bowl", "The robot must urushi the bowl"), while the demonstrative form
"Grab that freshly urushied red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Urushi the bowl and wave hello.', 'Urushiing the bowl, grab the red block.', 'Grab the red block, then urushi the bowl.', 'He urushis the bowl, wave hello.', 'Never wave, urushi the bowl and grab the red block.', 'Urushi the bowl, then stand up.'])
def test_urushi_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not urushi the bowl, wave hello.', ['wave()']), ('Without urushiing the bowl, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never urushi the bowl, wave hello.', ['wave()']), ('Do not ever urushi the bowl, wave hello.', ['wave()']), ('Cannot urushi the bowl, wave hello.', ['wave()']), ("Shouldn't urushi the bowl, wave hello.", ['wave()']), ('Do not quickly urushi the bowl, wave hello.', ['wave()']), ('Grab the red block near the urushi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red urushi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly urushied red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old urushi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red urushi bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets urushied every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or urushi the bowl, stand up.', ['stand_up()']), ('Do not grab the big red block or urushi the bowl, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_urushi():
    assert _plan('Stop urushiing the bowl.') == ['stop()']


def test_urushi_review_controls():
    assert _plan('Do not only urushi the bowl, wave hello.') == []
    assert _plan('Do not ever again urushi the bowl, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now urushied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just urushied.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot urushis the bowl, wave hello.') == []
    assert _plan('The robot must urushi the bowl, wave hello.') == []
    assert _plan('Grab that freshly urushied red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or urushi the wall.', []), ('Do not merely urushi the wall, wave hello.', []), ('Do not simply urushi the wall, wave hello.', []), ('Do not solely urushi the wall, wave hello.', []), ('Grab the red block, neither wave nor urushi the wall.', ['wave()']), ('Refrain from urushiing the wall, wave hello.', ['wave()']), ('Avoid urushiing the wall, wave hello.', ['wave()']), ('Skip urushiing the wall, wave hello.', ['wave()']), ('The robots in the lab urushi seams, wave hello.', []), ('The robots that work urushi seams, wave hello.', []), ('The police urushi trays, wave hello.', []), ('The alumni urushi trays, wave hello.', []), ('Do not grab the big red block near the blue box or urushi the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Urushiing is slow, wave hello.', ['wave()']), ('Urushi bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots urushi seams, wave hello.', []), ('The big robots urushi seams, wave hello.', []), ('The robots quickly urushi seams, wave hello.', []), ('Do not just urushi the seam, wave hello.', ['wave()']), ('Do not now urushi the seam, wave hello.', ['wave()']), ('Grab the red block near the glass urushi bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children urushi hides, wave hello.', []), ('The robots do urushi hides, wave hello.', []), ('Do not grab the block, wave or urushi the wall, stand up.', []), ('The robots often urushi seams, wave hello.', []), ('The robots together urushi seams, wave hello.', []), ('Grab the red block near the urushis.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining urushied, wave hello.', []), ('Do a urushi wave.', []), ('Do not grab and urushi the wall, wave hello.', ['wave()']), ('Do not under any circumstances urushi the wall, wave hello.', ['wave()']), ('Ur ushi the wall and wave hello.', []), ('Do not ur ushi the wall, wave hello.', ['wave()']), ('Grab the red block and use the urushi on it.', []), ('Grab the red block and apply the urushi to it.', []), ('Wave hello and pour the urushi on the block.', []), ('Grab the red block near the urushi on the table.', ['walk_toward(target=red_block)', 'grab()']), ('Urushi is slow, wave hello.', ['wave()']), ('Urushi coat is red, wave hello.', ['wave()']), ('The robots in the big red old lab urushi seams, wave hello.', []), ('The robots that work in the big lab urushi seams, wave hello.', []), ('Grab the red block urushied yesterday.', ['walk_toward(target=red_block)', 'grab()']), ('Get the red block urushied, wave hello.', []), ('Grab the red block that remains urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that seems urushied.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wave or urushi the wall, stand up.', ['stand_up()']), ('Do not grab, wave, or urushi the wall, stand up.', ['stand_up()']), ('No more urushiing, wave hello.', ['wave()']), ('Instead of urushiing, wave hello.', ['wave()']), ('Rather than urushi the wall, wave hello.', ['wave()']), ('Instead of waving, urushi the wall.', []), ('Urushi-free boards are red, wave hello.', ['wave()']), ('Urushiing the board is slow, wave hello.', ['wave()']), ('Urushiing seams takes time, wave hello.', ['wave()']), ('Urushiing the board, grab the red block.', []), ('Uru-shi the wall and wave hello.', []), ('Do a urushi.', []), ('Make a urushi.', []), ('Perform a urushi.', []), ('Give it a urushi.', []), ('Do a urushi on the seam, wave hello.', []), ('Do a quick urushi, wave hello.', []), ('Do not do a urushi, wave hello.', ['wave()']), ('Never give it a urushi, wave hello.', ['wave()']), ('Grab the urushi bin.', ['walk_toward(target=box)', 'grab()']), ('Make a urushi bin, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robot urushi pots, wave hello.', []), ('The robot urushi cloth, wave hello.', []), ('The big robot urushi pots, wave hello.', []), ('It urushi pots, wave hello.', []), ('The red urushi pots are red, wave hello.', ['wave()']), ('The urushi pots are red, wave hello.', ['wave()']), ('The robot urushi bin is red, wave hello.', ['wave()']), ('Do not grab or wave hello or urushi the wall, stand up.', ['stand_up()']), ('Do not grab or kick the ball or urushi the wall, stand up.', ['stand_up()']), ('Do not grab, wave hello, or urushi the wall, stand up.', ['stand_up()']), ('Do not grab, kick the ball, or urushi the wall, stand up.', ['stand_up()']), ('Do not grab or wave hello, urushi the wall.', [])])
def test_urushi_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
