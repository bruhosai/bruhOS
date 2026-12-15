"""Lactoferment instruction must not plan the rest and report success.

No whitelist skill can lactoferment, so planning the rest of the instruction
would seal a successful episode for lactofermenting that never happened. The
planner must return no plan instead, while negated ("do not lactoferment",
"without lactofermenting", coordinated "do not grab or lactoferment"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old lactoferment bin", "my red lactoferment bin", "the freshly lactofermented red block") --
and passive descriptions ("the red block that was lactofermented", "was just
lactofermented", "that got lactofermented", "that is getting lactofermented") plan exactly as
before, and stop still wins. "Do not only lactoferment ..." stays an
instruction; "do not ever again lactoferment ..." does not. The noun
exemption never covers a subject verb phrase ("The robot lactoferments
the cabbage", "The robot must lactoferment the cabbage"), while the demonstrative form
"Grab that freshly lactofermented red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Lactoferment the cabbage and wave hello.', 'Lactofermenting the cabbage, grab the red block.', 'Grab the red block, then lactoferment the cabbage.', 'He lactoferments the cabbage, wave hello.', 'Never wave, lactoferment the cabbage and grab the red block.', 'Lactoferment the cabbage, then stand up.'])
def test_lactoferment_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not lactoferment the cabbage, wave hello.', ['wave()']), ('Without lactofermenting the cabbage, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never lactoferment the cabbage, wave hello.', ['wave()']), ('Do not ever lactoferment the cabbage, wave hello.', ['wave()']), ('Cannot lactoferment the cabbage, wave hello.', ['wave()']), ("Shouldn't lactoferment the cabbage, wave hello.", ['wave()']), ('Do not quickly lactoferment the cabbage, wave hello.', ['wave()']), ('Grab the red block near the lactoferment bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red lactoferment bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly lactofermented red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old lactoferment bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red lactoferment bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets lactofermented every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or lactoferment the cabbage, stand up.', ['stand_up()']), ('Do not grab the big red block or lactoferment the cabbage, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_lactoferment():
    assert _plan('Stop lactofermenting the cabbage.') == ['stop()']


def test_lactoferment_review_controls():
    assert _plan('Do not only lactoferment the cabbage, wave hello.') == []
    assert _plan('Do not ever again lactoferment the cabbage, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now lactofermented.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just lactofermented.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot lactoferments the cabbage, wave hello.') == []
    assert _plan('The robot must lactoferment the cabbage, wave hello.') == []
    assert _plan('Grab that freshly lactofermented red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or lactoferment the wall.', []), ('Do not merely lactoferment the wall, wave hello.', []), ('Do not simply lactoferment the wall, wave hello.', []), ('Do not solely lactoferment the wall, wave hello.', []), ('Grab the red block, neither wave nor lactoferment the wall.', ['wave()']), ('Refrain from lactofermenting the wall, wave hello.', ['wave()']), ('Avoid lactofermenting the wall, wave hello.', ['wave()']), ('Skip lactofermenting the wall, wave hello.', ['wave()']), ('The robots in the lab lactoferment seams, wave hello.', []), ('The robots that work lactoferment seams, wave hello.', []), ('The police lactoferment trays, wave hello.', []), ('The alumni lactoferment trays, wave hello.', []), ('Do not grab the big red block near the blue box or lactoferment the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently lactofermented.', ['walk_toward(target=red_block)', 'grab()']), ('Lactofermenting is slow, wave hello.', ['wave()']), ('Lactoferment bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots lactoferment seams, wave hello.', []), ('The big robots lactoferment seams, wave hello.', []), ('The robots quickly lactoferment seams, wave hello.', []), ('Do not just lactoferment the seam, wave hello.', ['wave()']), ('Do not now lactoferment the seam, wave hello.', ['wave()']), ('Grab the red block near the glass lactoferment bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children lactoferment hides, wave hello.', []), ('The robots do lactoferment hides, wave hello.', []), ('Do not grab the block, wave or lactoferment the wall, stand up.', []), ('The robots often lactoferment seams, wave hello.', []), ('The robots together lactoferment seams, wave hello.', [])])
def test_lactoferment_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
