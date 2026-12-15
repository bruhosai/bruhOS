"""Card instruction must not plan the rest and report success.

No whitelist skill can card, so planning the rest of the instruction
would seal a successful episode for carding that never happened. The
planner must return no plan instead, while negated ("do not card",
"without carding") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Card the wool and wave hello.', 'Carding the wool, grab the red block.', 'Grab the red block, then card the wool.', 'He cards the wool, wave hello.', 'Never wave, card the wool and grab the red block.', 'Card the wool, then stand up.', 'After you carded the wool, wave hello.'])
def test_card_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not card the wool, wave hello.', ['wave()']), ('Without carding the wool, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never card the wool, wave hello.', ['wave()']), ('Do not ever card the wool, wave hello.', ['wave()']), ('Cannot card the wool, wave hello.', ['wave()']), ("Shouldn't card the wool, wave hello.", ['wave()']), ('Do not quickly card the wool, wave hello.', ['wave()']), ('Grab the carded red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the carded wool.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_card():
    assert _plan("Stop carding the wool.") == ["stop()"]
