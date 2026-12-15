"""Pierce instruction must not plan the rest and report success.

No whitelist skill can pierce, so planning the rest of the instruction
would seal a successful episode for piercing that never happened. The
planner must return no plan instead, while negated ("do not pierce",
"without piercing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pierce the sheet and wave hello.', 'Pierceping the sheet, grab the red block.', 'Grab the red block, then pierce the sheet.', 'He pierces the sheet, wave hello.', 'Never wave, pierce the sheet and grab the red block.', 'Pierce the sheet, then stand up.', 'After you pierced the sheet, wave hello.'])
def test_pierce_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pierce the sheet, wave hello.', ['wave()']), ('Without piercing the sheet, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pierce the sheet, wave hello.', ['wave()']), ('Do not ever pierce the sheet, wave hello.', ['wave()']), ('Cannot pierce the sheet, wave hello.', ['wave()']), ("Shouldn't pierce the sheet, wave hello.", ['wave()']), ('Do not quickly pierce the sheet, wave hello.', ['wave()']), ('Grab the pierced red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pierce.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pierce():
    assert _plan("Stop piercing the sheet.") == ["stop()"]
