"""Sip instruction must not plan the rest and report success.

No whitelist skill can sip, so planning the rest of the instruction
would seal a successful episode for sipping that never happened. The
planner must return no plan instead, while negated ("do not sip",
"without sipping") and noun/adjective uses -- including modified ones
("the red sip bin", "the freshly sipped red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sip the tea and wave hello.', 'Sipping the tea, grab the red block.', 'Grab the red block, then sip the tea.', 'He sips the tea, wave hello.', 'Never wave, sip the tea and grab the red block.', 'Sip the tea, then stand up.'])
def test_sip_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sip the tea, wave hello.', ['wave()']), ('Without sipping the tea, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sip the tea, wave hello.', ['wave()']), ('Do not ever sip the tea, wave hello.', ['wave()']), ('Cannot sip the tea, wave hello.', ['wave()']), ("Shouldn't sip the tea, wave hello.", ['wave()']), ('Do not quickly sip the tea, wave hello.', ['wave()']), ('Grab the red block near the sip bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sip bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sipped red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sipped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sipped.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new sip bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sip():
    assert _plan('Stop sipping the tea.') == ['stop()']
