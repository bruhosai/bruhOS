"""Bookbind instruction must not plan the rest and report success.

No whitelist skill can bookbind, so planning the rest of the instruction
would seal a successful episode for bookbinding that never happened. The
planner must return no plan instead, while negated ("do not bookbind",
"without bookbinding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Bookbind the pages and wave hello.', 'Bookbinding the pages, grab the red block.', 'Grab the red block, then bookbind the pages.', 'He bookbinds the pages, wave hello.', 'Never wave, bookbind the pages and grab the red block.', 'Bookbind the pages, then stand up.', 'After you bookbound the pages, wave hello.'])
def test_bookbind_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not bookbind the pages, wave hello.', ['wave()']), ('Without bookbinding the pages, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never bookbind the pages, wave hello.', ['wave()']), ('Do not ever bookbind the pages, wave hello.', ['wave()']), ('Cannot bookbind the pages, wave hello.', ['wave()']), ("Shouldn't bookbind the pages, wave hello.", ['wave()']), ('Do not quickly bookbind the pages, wave hello.', ['wave()']), ('Grab the bookbound red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the bookbound volume.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bookbind():
    assert _plan("Stop bookbinding the pages.") == ["stop()"]
