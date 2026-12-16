"""Toggle instruction must not plan the rest and report success.

No whitelist skill can toggle, so planning the rest of the instruction
would seal a successful episode for toggling that never happened. The
planner must return no plan instead, while negated ("do not toggle",
"without toggling") and noun/adjective uses -- including modified ones
("the red toggle bin", "the freshly toggled red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Toggle the switch and wave hello.', 'Toggling the switch, grab the red block.', 'Grab the red block, then toggle the switch.', 'He toggles the switch, wave hello.', 'Never wave, toggle the switch and grab the red block.', 'Toggle the switch, then stand up.'])
def test_toggle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not toggle the switch, wave hello.', ['wave()']), ('Without toggling the switch, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never toggle the switch, wave hello.', ['wave()']), ('Do not ever toggle the switch, wave hello.', ['wave()']), ('Cannot toggle the switch, wave hello.', ['wave()']), ("Shouldn't toggle the switch, wave hello.", ['wave()']), ('Do not quickly toggle the switch, wave hello.', ['wave()']), ('Grab the red block near the toggle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red toggle bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly toggled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was toggled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly toggled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new toggle bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_toggle():
    assert _plan('Stop toggling the switch.') == ['stop()']
