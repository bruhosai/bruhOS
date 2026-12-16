import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, Observation(t=0, frame=0), [])]


@pytest.mark.parametrize("instruction", [
    'Duck and wave hello.',
    'Wave while ducking.',
    'Squat and grab the red block.',
    'Kick the ball while squatting.',
    'Follow the line ducking.',
    'Carry the red block to the box while squatting.',
    'Look at the red block while ducking.',
    'Never wave, duck and grab the red block.',
    'Without ducking, squat and grab the red block.',
    'She ducks and waves hello.',
])
def test_duck_squat_instructions_plan_nothing(instruction):
    # No whitelist skill can express a duck/squat, so planning the rest
    # would report success for a movement that never happened.
    assert _plan(instruction) == []


@pytest.mark.parametrize("instruction,expected", [
    ('Walk to the red block.', ['walk_toward']),
    ('Walk to the red block without ducking.', ['walk_toward']),
    ('Walk to the red block, do not squat.', ['walk_toward']),
    ('Never squat, wave hello.', ['wave']),
    ('Do not ever duck, wave hello.', ['wave']),
    ('Stop ducking.', ['stop']),
    ('Cannot duck, wave hello.', ['wave']),
    ("Can't duck, wave hello.", ['wave']),
    ("Won't duck, wave hello.", ['wave']),
])
def test_controls_still_plan(instruction, expected):
    assert _plan(instruction) == expected
