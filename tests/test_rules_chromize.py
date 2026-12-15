"""Chromize instruction must not plan the rest and report success.

No whitelist skill can chromize, so planning the rest of the instruction
would seal a successful episode for chromizing that never happened. The
planner must return no plan instead, while negated ("do not chromize",
"without chromizing", coordinated "do not grab or chromize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old chromize bin", "my red chromize bin", "the freshly chromized red block") --
and passive descriptions ("the red block that was chromized", "was just
chromized", "that got chromized", "that is getting chromized") plan exactly as
before, and stop still wins. "Do not only chromize ..." stays an
instruction; "do not ever again chromize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot chromizes
the steel", "The robot must chromize the steel"), while the demonstrative form
"Grab that freshly chromized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Chromize the steel and wave hello.', 'Chromizing the steel, grab the red block.', 'Grab the red block, then chromize the steel.', 'He chromizes the steel, wave hello.', 'Never wave, chromize the steel and grab the red block.', 'Chromize the steel, then stand up.'])
def test_chromize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not chromize the steel, wave hello.', ['wave()']), ('Without chromizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never chromize the steel, wave hello.', ['wave()']), ('Do not ever chromize the steel, wave hello.', ['wave()']), ('Cannot chromize the steel, wave hello.', ['wave()']), ("Shouldn't chromize the steel, wave hello.", ['wave()']), ('Do not quickly chromize the steel, wave hello.', ['wave()']), ('Grab the red block near the chromize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red chromize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly chromized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old chromize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red chromize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets chromized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or chromize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or chromize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_chromize():
    assert _plan('Stop chromizing the steel.') == ['stop()']


def test_chromize_review_controls():
    assert _plan('Do not only chromize the steel, wave hello.') == []
    assert _plan('Do not ever again chromize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now chromized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just chromized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot chromizes the steel, wave hello.') == []
    assert _plan('The robot must chromize the steel, wave hello.') == []
    assert _plan('Grab that freshly chromized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or chromize the wall.', []), ('Do not merely chromize the wall, wave hello.', []), ('Do not simply chromize the wall, wave hello.', []), ('Do not solely chromize the wall, wave hello.', []), ('Do not grab or chromize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or chromize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor chromize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from chromizing the wall, wave hello.', ['wave()']), ('Avoid chromizing the wall, wave hello.', ['wave()']), ('Skip chromizing the wall, wave hello.', ['wave()']), ('The robots in the lab chromize seams, wave hello.', []), ('The robots that work chromize seams, wave hello.', []), ('The police chromize trays, wave hello.', []), ('The alumni chromize trays, wave hello.', []), ('Do not grab the big red block near the blue box or chromize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently chromized.', ['walk_toward(target=red_block)', 'grab()']), ('Chromizing is slow, wave hello.', ['wave()']), ('Chromize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots chromize seams, wave hello.', []), ('The big robots chromize seams, wave hello.', []), ('The robots quickly chromize seams, wave hello.', []), ('Do not just chromize the seam, wave hello.', ['wave()']), ('Do not now chromize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass chromize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children chromize hides, wave hello.', []), ('The robots do chromize hides, wave hello.', []), ('Do not grab the block, wave or chromize the wall, stand up.', []), ('The robots often chromize seams, wave hello.', []), ('The robots together chromize seams, wave hello.', [])])
def test_chromize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
