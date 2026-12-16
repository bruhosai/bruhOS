"""Varnish instruction must not plan the rest and report success.

No whitelist skill can varnish, so planning the rest of the instruction
would seal a successful episode for varnishing that never happened. The
planner must return no plan instead, while negated ("do not varnish",
"without varnishing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Varnish the table and wave hello.', 'Varnishing the table, grab the red block.', 'Grab the red block, then varnish the table.', 'He varnishes the table, wave hello.', 'Never wave, varnish the table and grab the red block.', 'Varnish the table, then stand up.'])
def test_varnish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not varnish the table, wave hello.', ['wave()']), ('Without varnishing the table, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never varnish the table, wave hello.', ['wave()']), ('Do not ever varnish the table, wave hello.', ['wave()']), ('Cannot varnish the table, wave hello.', ['wave()']), ("Shouldn't varnish the table, wave hello.", ['wave()']), ('Do not quickly varnish the table, wave hello.', ['wave()']), ('Grab the varnish red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the nail varnish red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_varnish():
    assert _plan('Stop varnishing the table.') == ["stop()"]
