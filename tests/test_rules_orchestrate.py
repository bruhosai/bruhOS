"""Orchestrate instruction must not plan the rest and report success.

No whitelist skill can orchestrate, so planning the rest of the instruction
would seal a successful episode for orchestrating that never happened. The
planner must return no plan instead, while negated ("do not orchestrate",
"without orchestrating") and noun/adjective uses -- including modified ones
("the red orchestrate bin", "the freshly orchestrated red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Orchestrate the performance and wave hello.', 'Orchestrating the performance, grab the red block.', 'Grab the red block, then orchestrate the performance.', 'He orchestrates the performance, wave hello.', 'Never wave, orchestrate the performance and grab the red block.', 'Orchestrate the performance, then stand up.'])
def test_orchestrate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not orchestrate the performance, wave hello.', ['wave()']), ('Without orchestrating the performance, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never orchestrate the performance, wave hello.', ['wave()']), ('Do not ever orchestrate the performance, wave hello.', ['wave()']), ('Cannot orchestrate the performance, wave hello.', ['wave()']), ("Shouldn't orchestrate the performance, wave hello.", ['wave()']), ('Do not quickly orchestrate the performance, wave hello.', ['wave()']), ('Grab the red block near the orchestrate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red orchestrate bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly orchestrated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was orchestrated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly orchestrated.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new orchestrate bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_orchestrate():
    assert _plan('Stop orchestrating the performance.') == ['stop()']
