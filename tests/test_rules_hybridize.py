"""Hybridize instruction must not plan the rest and report success.

No whitelist skill can hybridize, so planning the rest of the instruction
would seal a successful episode for hybridizing that never happened. The
planner must return no plan instead (including "do not only hybridize",
where "only" does not negate the instruction), while negated ("do not
hybridize", "without hybridizing", coordinated "do not grab or hybridize"),
noun/adjective uses -- including modified and compound ones ("the red
shiny new hybridize bin", "the very big red shiny new hybridize bin", "my red
hybridize bin", "the freshly hybridized red block") -- and passive
descriptions ("the red block that was hybridized", "was freshly hybridized",
"is now hybridized", "was already hybridized", "that got hybridized", "that is
getting hybridized") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Hybridize the orchids and wave hello.', 'Hybridizing the orchids, grab the red block.', 'Grab the red block, then hybridize the orchids.', 'He hybridizes the orchids, wave hello.', 'Never wave, hybridize the orchids and grab the red block.', 'Hybridize the orchids, then stand up.', 'Do not only hybridize the orchids, wave hello.'])
def test_hybridize_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not hybridize the orchids, wave hello.', ['wave()']), ('Without hybridizing the orchids, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never hybridize the orchids, wave hello.', ['wave()']), ('Do not ever hybridize the orchids, wave hello.', ['wave()']), ("Shouldn't hybridize the orchids, wave hello.", ['wave()']), ('Do not quickly hybridize the orchids, wave hello.', ['wave()']), ('Grab the red block near the hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly hybridized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the very big red shiny new hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was already hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets hybridized every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or hybridize the orchids, stand up.', ['stand_up()']), ('Do not grab the big red block or hybridize the orchids, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hybridize():
    assert _plan('Stop hybridizing the orchids.') == ['stop()']


@pytest.mark.parametrize("text,expected", [('The robot hybridizes the plants, wave hello.', []), ('The robot must hybridize the plants, wave hello.', []), ('My robot hybridizes the plants, wave hello.', []), ('Grab that freshly hybridized red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not ever again hybridize the plants, wave hello.', ['wave()']), ('Do not only hybridize the plants, wave hello.', []), ('Grab the red block near the big shiny new red hybridize bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was just hybridized.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is now hybridized.', ['walk_toward(target=red_block)', 'grab()'])])
def test_hybridize_subject_and_demonstrative_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or hybridize the wall.', []), ('Do not merely hybridize the wall, wave hello.', []), ('Do not simply hybridize the wall, wave hello.', []), ('Do not grab or hybridize the wall, wave hello.', ['wave()']), ('Do not grab the big red block or hybridize the wall, wave hello.', ['wave()']), ('The robots hybridize seams, wave hello.', []), ('The big robots hybridize seams, wave hello.', []), ('The robots quickly hybridize seams, wave hello.', []), ('Do not just hybridize the seam, wave hello.', ['wave()']), ('Do not now hybridize the seam, wave hello.', ['wave()']), ('Grab the red block near the glass hybridize bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_hybridize_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
