"""Wetfelt instruction must not plan the rest and report success.

No whitelist skill can wetfelt, so planning the rest of the instruction
would seal a successful episode for wetfelting that never happened. The
planner must return no plan instead, while negated ("do not wetfelt",
"without wetfelting", coordinated "do not grab or wetfelt"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old wetfelt bin", "my red wetfelt bin", "the freshly wetfelted red block") --
and passive descriptions ("the red block that was wetfelted", "was just
wetfelted", "that got wetfelted", "that is getting wetfelted") plan exactly as
before, and stop still wins. "Do not only wetfelt ..." stays an
instruction; "do not ever again wetfelt ..." does not. The noun
exemption never covers a subject verb phrase ("The robot wetfelts
the wool", "The robot must wetfelt the wool"), while the demonstrative form
"Grab that freshly wetfelted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Wetfelt the wool and wave hello.', 'Wetfelting the wool, grab the red block.', 'Grab the red block, then wetfelt the wool.', 'He wetfelts the wool, wave hello.', 'Never wave, wetfelt the wool and grab the red block.', 'Wetfelt the wool, then stand up.'])
def test_wetfelt_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not wetfelt the wool, wave hello.', ['wave()']), ('Without wetfelting the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never wetfelt the wool, wave hello.', ['wave()']), ('Do not ever wetfelt the wool, wave hello.', ['wave()']), ('Cannot wetfelt the wool, wave hello.', ['wave()']), ("Shouldn't wetfelt the wool, wave hello.", ['wave()']), ('Do not quickly wetfelt the wool, wave hello.', ['wave()']), ('Grab the red block near the wetfelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red wetfelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly wetfelted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old wetfelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red wetfelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets wetfelted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or wetfelt the wool, stand up.', ['stand_up()']), ('Do not grab the big red block or wetfelt the wool, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_wetfelt():
    assert _plan('Stop wetfelting the wool.') == ['stop()']


def test_wetfelt_review_controls():
    assert _plan('Do not only wetfelt the wool, wave hello.') == []
    assert _plan('Do not ever again wetfelt the wool, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now wetfelted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just wetfelted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot wetfelts the wool, wave hello.') == []
    assert _plan('The robot must wetfelt the wool, wave hello.') == []
    assert _plan('Grab that freshly wetfelted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or wetfelt the wall.', []), ('Do not merely wetfelt the wall, wave hello.', []), ('Do not simply wetfelt the wall, wave hello.', []), ('Do not solely wetfelt the wall, wave hello.', []), ('Do not grab or wetfelt the wall, wave hello.', ['wave()']), ('Do not grab the big red block or wetfelt the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor wetfelt the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from wetfelting the wall, wave hello.', ['wave()']), ('Avoid wetfelting the wall, wave hello.', ['wave()']), ('Skip wetfelting the wall, wave hello.', ['wave()']), ('The robots in the lab wetfelt seams, wave hello.', []), ('The robots that work wetfelt seams, wave hello.', []), ('The police wetfelt trays, wave hello.', []), ('The alumni wetfelt trays, wave hello.', []), ('Do not grab the big red block near the blue box or wetfelt the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently wetfelted.', ['walk_toward(target=red_block)', 'grab()']), ('Wetfelting is slow, wave hello.', ['wave()']), ('Wetfelt bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Wet-felt the wool and wave hello.', []), ('Wet felting the wool, grab the red block.', []), ('Do not wet felt the wool, wave hello.', ['wave()']), ('The robots wetfelt seams, wave hello.', []), ('The big robots wetfelt seams, wave hello.', []), ('The robots quickly wetfelt seams, wave hello.', []), ('Do not just wetfelt the seam, wave hello.', ['wave()']), ('Do not now wetfelt the seam, wave hello.', ['wave()']), ('Grab the red block near the glass wetfelt bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children wetfelt hides, wave hello.', []), ('The robots do wetfelt hides, wave hello.', []), ('Do not grab the block, wave or wetfelt the wall, stand up.', []), ('The robots often wetfelt seams, wave hello.', []), ('The robots together wetfelt seams, wave hello.', [])])
def test_wetfelt_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
