"""Tuft instruction must not plan the rest and report success.

No whitelist skill can tuft, so planning the rest of the instruction
would seal a successful episode for tufting that never happened. The
planner must return no plan instead, while negated ("do not tuft",
"without tufting", coordinated "do not grab or tuft"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old tuft bin", "my red tuft bin", "the freshly tufted red block") --
and passive descriptions ("the red block that was tufted", "was just
tufted", "that got tufted", "that is getting tufted") plan exactly as
before, and stop still wins. "Do not only tuft ..." stays an
instruction; "do not ever again tuft ..." does not. The noun
exemption never covers a subject verb phrase ("The robot tufts
the rug", "The robot must tuft the rug"), while the demonstrative form
"Grab that freshly tufted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Tuft the rug and wave hello.', 'Tufting the rug, grab the red block.', 'Grab the red block, then tuft the rug.', 'He tufts the rug, wave hello.', 'Never wave, tuft the rug and grab the red block.', 'Tuft the rug, then stand up.'])
def test_tuft_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not tuft the rug, wave hello.', ['wave()']), ('Without tufting the rug, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never tuft the rug, wave hello.', ['wave()']), ('Do not ever tuft the rug, wave hello.', ['wave()']), ('Cannot tuft the rug, wave hello.', ['wave()']), ("Shouldn't tuft the rug, wave hello.", ['wave()']), ('Do not quickly tuft the rug, wave hello.', ['wave()']), ('Grab the red block near the tuft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red tuft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly tufted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old tuft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red tuft bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets tufted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or tuft the rug, stand up.', ['stand_up()']), ('Do not grab the big red block or tuft the rug, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tuft():
    assert _plan('Stop tufting the rug.') == ['stop()']


def test_tuft_review_controls():
    assert _plan('Do not only tuft the rug, wave hello.') == []
    assert _plan('Do not ever again tuft the rug, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now tufted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just tufted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot tufts the rug, wave hello.') == []
    assert _plan('The robot must tuft the rug, wave hello.') == []
    assert _plan('Grab that freshly tufted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or tuft the wall.', []), ('Do not merely tuft the wall, wave hello.', []), ('Do not simply tuft the wall, wave hello.', []), ('Do not solely tuft the wall, wave hello.', []), ('Do not grab or tuft the wall, wave hello.', ['wave()']), ('Do not grab the big red block or tuft the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor tuft the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from tufting the wall, wave hello.', ['wave()']), ('Avoid tufting the wall, wave hello.', ['wave()']), ('Skip tufting the wall, wave hello.', ['wave()']), ('The robots in the lab tuft seams, wave hello.', []), ('The robots that work tuft seams, wave hello.', []), ('The police tuft trays, wave hello.', []), ('The alumni tuft trays, wave hello.', []), ('Do not grab the big red block near the blue box or tuft the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently tufted.', ['walk_toward(target=red_block)', 'grab()']), ('Tufting is slow, wave hello.', ['wave()']), ('Tuft bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the tufts.', ['walk_toward(target=red_block)', 'grab()']), ('Get the interlining tufted, wave hello.', []), ('Do a tuft wave.', []), ('Do not grab and tuft the wall, wave hello.', ['wave()']), ('Do not under any circumstances tuft the wall, wave hello.', ['wave()']), ('Tu ft the wall and wave hello.', []), ('Do not tu ft the wall, wave hello.', ['wave()']), ('The robots tuft seams, wave hello.', []), ('The big robots tuft seams, wave hello.', []), ('The robots quickly tuft seams, wave hello.', []), ('Do not just tuft the seam, wave hello.', ['wave()']), ('Do not now tuft the seam, wave hello.', ['wave()']), ('Grab the red block near the glass tuft bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children tuft hides, wave hello.', []), ('The robots do tuft hides, wave hello.', []), ('Do not grab the block, wave or tuft the wall, stand up.', []), ('The robots often tuft seams, wave hello.', []), ('The robots together tuft seams, wave hello.', [])])
def test_tuft_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
