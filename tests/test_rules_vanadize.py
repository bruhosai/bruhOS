"""Vanadize instruction must not plan the rest and report success.

No whitelist skill can vanadize, so planning the rest of the instruction
would seal a successful episode for vanadizing that never happened. The
planner must return no plan instead, while negated ("do not vanadize",
"without vanadizing", coordinated "do not grab or vanadize"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old vanadize bin", "my red vanadize bin", "the freshly vanadized red block") --
and passive descriptions ("the red block that was vanadized", "was just
vanadized", "that got vanadized", "that is getting vanadized") plan exactly as
before, and stop still wins. "Do not only vanadize ..." stays an
instruction; "do not ever again vanadize ..." does not. The noun
exemption never covers a subject verb phrase ("The robot vanadizes
the steel", "The robot must vanadize the steel"), while the demonstrative form
"Grab that freshly vanadized red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Vanadize the steel and wave hello.', 'Vanadizing the steel, grab the red block.', 'Grab the red block, then vanadize the steel.', 'He vanadizes the steel, wave hello.', 'Never wave, vanadize the steel and grab the red block.', 'Vanadize the steel, then stand up.'])
def test_vanadize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not vanadize the steel, wave hello.', ['wave()']), ('Without vanadizing the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never vanadize the steel, wave hello.', ['wave()']), ('Do not ever vanadize the steel, wave hello.', ['wave()']), ('Cannot vanadize the steel, wave hello.', ['wave()']), ("Shouldn't vanadize the steel, wave hello.", ['wave()']), ('Do not quickly vanadize the steel, wave hello.', ['wave()']), ('Grab the red block near the vanadize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red vanadize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly vanadized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old vanadize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red vanadize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets vanadized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or vanadize the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or vanadize the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_vanadize():
    assert _plan('Stop vanadizing the steel.') == ['stop()']


def test_vanadize_review_controls():
    assert _plan('Do not only vanadize the steel, wave hello.') == []
    assert _plan('Do not ever again vanadize the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now vanadized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just vanadized.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot vanadizes the steel, wave hello.') == []
    assert _plan('The robot must vanadize the steel, wave hello.') == []
    assert _plan('Grab that freshly vanadized red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or vanadize the wall.', []), ('Do not merely vanadize the wall, wave hello.', []), ('Do not simply vanadize the wall, wave hello.', []), ('Do not solely vanadize the wall, wave hello.', []), ('Do not grab or vanadize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or vanadize the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor vanadize the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from vanadizing the wall, wave hello.', ['wave()']), ('Avoid vanadizing the wall, wave hello.', ['wave()']), ('Skip vanadizing the wall, wave hello.', ['wave()']), ('The robots in the lab vanadize seams, wave hello.', []), ('The robots that work vanadize seams, wave hello.', []), ('The police vanadize trays, wave hello.', []), ('The alumni vanadize trays, wave hello.', []), ('Do not grab the big red block near the blue box or vanadize the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently vanadized.', ['walk_toward(target=red_block)', 'grab()']), ('Vanadizing is slow, wave hello.', ['wave()']), ('Vanadize bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots vanadize seams, wave hello.', []), ('The big robots vanadize seams, wave hello.', []), ('The robots quickly vanadize seams, wave hello.', []), ('Do not just vanadize the seam, wave hello.', ['wave()']), ('Do not now vanadize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass vanadize bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children vanadize hides, wave hello.', []), ('The robots do vanadize hides, wave hello.', []), ('Do not grab the block, wave or vanadize the wall, stand up.', []), ('The robots often vanadize seams, wave hello.', []), ('The robots together vanadize seams, wave hello.', [])])
def test_vanadize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
