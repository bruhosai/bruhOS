"""Render instruction must not plan the rest and report success.

No whitelist skill can render, so planning the rest of the instruction
would seal a successful episode for rendering that never happened. The
planner must return no plan instead, while negated ("do not render",
"without rendering") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Render the fat and wave hello.', 'Rendering the fat, grab the red block.', 'Grab the red block, then render the fat.', 'He renders the fat, wave hello.', 'Never wave, render the fat and grab the red block.', 'Render the fat, then stand up.', 'After you rendered the fat, wave hello.'])
def test_render_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not render the fat, wave hello.', ['wave()']), ('Without rendering the fat, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never render the fat, wave hello.', ['wave()']), ('Do not ever render the fat, wave hello.', ['wave()']), ('Cannot render the fat, wave hello.', ['wave()']), ("Shouldn't render the fat, wave hello.", ['wave()']), ('Do not quickly render the fat, wave hello.', ['wave()']), ('Grab the render red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the rendered red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_render():
    assert _plan("Stop rendering the fat.") == ["stop()"]
