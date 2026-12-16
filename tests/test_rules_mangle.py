"""Mangle instruction must not plan the rest and report success.

No whitelist skill can mangle, so planning the rest of the instruction
would seal a successful episode for mangling that never happened. The
planner must return no plan instead, while negated ("do not mangle",
"without mangling") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mangle the cloth and wave hello.', 'Mangling the cloth, grab the red block.', 'Grab the red block, then mangle the cloth.', 'He mangles the cloth, wave hello.', 'Never wave, mangle the cloth and grab the red block.', 'Mangle the cloth, then stand up.', 'After you mangled the cloth, wave hello.'])
def test_mangle_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mangle the cloth, wave hello.', ['wave()']), ('Without mangling the cloth, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mangle the cloth, wave hello.', ['wave()']), ('Do not ever mangle the cloth, wave hello.', ['wave()']), ('Cannot mangle the cloth, wave hello.', ['wave()']), ("Shouldn't mangle the cloth, wave hello.", ['wave()']), ('Do not quickly mangle the cloth, wave hello.', ['wave()']), ('Grab the mangled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the mangled cloth.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mangle():
    assert _plan("Stop mangling the cloth.") == ["stop()"]
