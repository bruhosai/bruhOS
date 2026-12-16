"""Disassemble instruction must not plan the rest and report success.

No whitelist skill can disassemble, so planning the rest of the instruction
would seal a successful episode for disassembling that never happened. The
planner must return no plan instead, while negated ("do not disassemble",
"without disassembling") and noun/adjective uses -- including modified ones
("the red disassemble bin", "the freshly disassembled red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Disassemble the chair and wave hello.', 'Disassembling the chair, grab the red block.', 'Grab the red block, then disassemble the chair.', 'He disassembles the chair, wave hello.', 'Never wave, disassemble the chair and grab the red block.', 'Disassemble the chair, then stand up.'])
def test_disassemble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not disassemble the chair, wave hello.', ['wave()']), ('Without disassembling the chair, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never disassemble the chair, wave hello.', ['wave()']), ('Do not ever disassemble the chair, wave hello.', ['wave()']), ('Cannot disassemble the chair, wave hello.', ['wave()']), ("Shouldn't disassemble the chair, wave hello.", ['wave()']), ('Do not quickly disassemble the chair, wave hello.', ['wave()']), ('Grab the red block near the disassemble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red disassemble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly disassembled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was disassembled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly disassembled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new disassemble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_disassemble():
    assert _plan('Stop disassembling the chair.') == ['stop()']
