"""Preshape instruction must not plan the rest and report success.

No whitelist skill can preshape, so planning the rest of the instruction
would seal a successful episode for preshaping that never happened. The
planner must return no plan instead, while negated ("do not preshape",
"without preshaping", coordinated "do not grab or preshape"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old preshape bin", "my red preshape bin", "the freshly preshaped red block") --
and passive descriptions ("the red block that was preshaped", "was just
preshaped", "that got preshaped", "that is getting preshaped") plan exactly as
before, and stop still wins. "Do not only preshape ..." stays an
instruction; "do not ever again preshape ..." does not. The noun
exemption never covers a subject verb phrase ("The robot preshapes
the dough", "The robot must preshape the dough"), while the demonstrative form
"Grab that freshly preshaped red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Preshape the dough and wave hello.', 'Preshaping the dough, grab the red block.', 'Grab the red block, then preshape the dough.', 'He preshapes the dough, wave hello.', 'Never wave, preshape the dough and grab the red block.', 'Preshape the dough, then stand up.'])
def test_preshape_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not preshape the dough, wave hello.', ['wave()']), ('Without preshaping the dough, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never preshape the dough, wave hello.', ['wave()']), ('Do not ever preshape the dough, wave hello.', ['wave()']), ('Cannot preshape the dough, wave hello.', ['wave()']), ("Shouldn't preshape the dough, wave hello.", ['wave()']), ('Do not quickly preshape the dough, wave hello.', ['wave()']), ('Grab the red block near the preshape bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red preshape bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly preshaped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old preshape bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red preshape bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets preshaped every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or preshape the dough, stand up.', ['stand_up()']), ('Do not grab the big red block or preshape the dough, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_preshape():
    assert _plan('Stop preshaping the dough.') == ['stop()']


def test_preshape_review_controls():
    assert _plan('Do not only preshape the dough, wave hello.') == []
    assert _plan('Do not ever again preshape the dough, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now preshaped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just preshaped.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot preshapes the dough, wave hello.') == []
    assert _plan('The robot must preshape the dough, wave hello.') == []
    assert _plan('Grab that freshly preshaped red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or preshape the wall.', []), ('Do not merely preshape the wall, wave hello.', []), ('Do not simply preshape the wall, wave hello.', []), ('Do not solely preshape the wall, wave hello.', []), ('Do not grab or preshape the wall, wave hello.', ['wave()']), ('Do not grab the big red block or preshape the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor preshape the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from preshaping the wall, wave hello.', ['wave()']), ('Avoid preshaping the wall, wave hello.', ['wave()']), ('Skip preshaping the wall, wave hello.', ['wave()']), ('The robots in the lab preshape seams, wave hello.', []), ('The robots that work preshape seams, wave hello.', []), ('The police preshape trays, wave hello.', []), ('The alumni preshape trays, wave hello.', []), ('Do not grab the big red block near the blue box or preshape the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently preshaped.', ['walk_toward(target=red_block)', 'grab()']), ('Preshaping is slow, wave hello.', ['wave()']), ('Preshape bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the preshapes.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining preshaped, wave hello.', []), ('Do a preshape wave.', []), ('Do not grab and preshape the wall, wave hello.', ['wave()']), ('Do not under any circumstances preshape the wall, wave hello.', ['wave()']), ('Pr eshape the wall and wave hello.', []), ('Do not pr eshape the wall, wave hello.', ['wave()']), ('The robots preshape seams, wave hello.', []), ('The big robots preshape seams, wave hello.', []), ('The robots quickly preshape seams, wave hello.', []), ('Do not just preshape the seam, wave hello.', ['wave()']), ('Do not now preshape the seam, wave hello.', ['wave()']), ('Grab the red block near the glass preshape bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children preshape hides, wave hello.', []), ('The robots do preshape hides, wave hello.', []), ('Do not grab the block, wave or preshape the wall, stand up.', []), ('The robots often preshape seams, wave hello.', []), ('The robots together preshape seams, wave hello.', [])])
def test_preshape_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
