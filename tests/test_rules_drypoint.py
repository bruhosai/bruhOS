"""Drypoint instruction must not plan the rest and report success.

No whitelist skill can drypoint, so planning the rest of the instruction
would seal a successful episode for drypointing that never happened. The
planner must return no plan instead, while negated ("do not drypoint",
"without drypointing", coordinated "do not grab or drypoint"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old drypoint bin", "my red drypoint bin", "the freshly drypointed red block") --
and passive descriptions ("the red block that was drypointed", "was just
drypointed", "that got drypointed", "that is getting drypointed") plan exactly as
before, and stop still wins. "Do not only drypoint ..." stays an
instruction; "do not ever again drypoint ..." does not. The noun
exemption never covers a subject verb phrase ("The robot drypoints
the plate", "The robot must drypoint the plate"), while the demonstrative form
"Grab that freshly drypointed red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Drypoint the plate and wave hello.', 'Drypointing the plate, grab the red block.', 'Grab the red block, then drypoint the plate.', 'He drypoints the plate, wave hello.', 'Never wave, drypoint the plate and grab the red block.', 'Drypoint the plate, then stand up.'])
def test_drypoint_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not drypoint the plate, wave hello.', ['wave()']), ('Without drypointing the plate, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never drypoint the plate, wave hello.', ['wave()']), ('Do not ever drypoint the plate, wave hello.', ['wave()']), ('Cannot drypoint the plate, wave hello.', ['wave()']), ("Shouldn't drypoint the plate, wave hello.", ['wave()']), ('Do not quickly drypoint the plate, wave hello.', ['wave()']), ('Grab the red block near the drypoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red drypoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly drypointed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old drypoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red drypoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets drypointed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or drypoint the plate, stand up.', ['stand_up()']), ('Do not grab the big red block or drypoint the plate, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_drypoint():
    assert _plan('Stop drypointing the plate.') == ['stop()']


def test_drypoint_review_controls():
    assert _plan('Do not only drypoint the plate, wave hello.') == []
    assert _plan('Do not ever again drypoint the plate, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now drypointed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just drypointed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot drypoints the plate, wave hello.') == []
    assert _plan('The robot must drypoint the plate, wave hello.') == []
    assert _plan('Grab that freshly drypointed red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or drypoint the wall.', []), ('Do not merely drypoint the wall, wave hello.', []), ('Do not simply drypoint the wall, wave hello.', []), ('Do not solely drypoint the wall, wave hello.', []), ('Grab the red block, neither wave nor drypoint the wall.', ['wave()']), ('Refrain from drypointing the wall, wave hello.', ['wave()']), ('Avoid drypointing the wall, wave hello.', ['wave()']), ('Skip drypointing the wall, wave hello.', ['wave()']), ('The robots in the lab drypoint seams, wave hello.', []), ('The robots that work drypoint seams, wave hello.', []), ('The police drypoint trays, wave hello.', []), ('The alumni drypoint trays, wave hello.', []), ('Do not grab the big red block near the blue box or drypoint the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently drypointed.', ['walk_toward(target=red_block)', 'grab()']), ('Drypointing is slow, wave hello.', ['wave()']), ('Drypoint bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots drypoint seams, wave hello.', []), ('The big robots drypoint seams, wave hello.', []), ('The robots quickly drypoint seams, wave hello.', []), ('Do not just drypoint the seam, wave hello.', ['wave()']), ('Do not now drypoint the seam, wave hello.', ['wave()']), ('Grab the red block near the glass drypoint bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children drypoint hides, wave hello.', []), ('The robots do drypoint hides, wave hello.', []), ('Do not grab the block, wave or drypoint the wall, stand up.', []), ('The robots often drypoint seams, wave hello.', []), ('The robots together drypoint seams, wave hello.', [])])
def test_drypoint_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
