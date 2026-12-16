import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, Observation(t=0, frame=0), [])]


@pytest.mark.parametrize("instruction", [
    'Dig and grab the red block.',
    'Wave while digging.',
    'Kick the ball while digging.',
    'Follow the line digging.',
    'Carry the red block to the box while digging.',
    'Look at the red block while digging.',
    'Dig a hole and wave hello.',
    'Never wave, dig and grab the red block.',
])
def test_dig_instructions_plan_nothing(instruction):
    # No whitelist skill can express a dig, so planning the rest
    # would report success for a movement that never happened.
    assert _plan(instruction) == []


@pytest.mark.parametrize("instruction,expected", [
    ('Walk to the red block.', ['walk_toward']),
    ('Walk to the red block without digging.', ['walk_toward']),
    ('Walk to the red block, do not dig.', ['walk_toward']),
    ('Never dig, wave hello.', ['wave']),
    ('Do not ever dig, wave hello.', ['wave']),
    ('Stop digging.', ['stop']),
    ('Cannot dig, wave hello.', ['wave']),
    ("Can't dig, wave hello.", ['wave']),
    ("Won't dig, wave hello.", ['wave']),
])
def test_controls_still_plan(instruction, expected):
    assert _plan(instruction) == expected
