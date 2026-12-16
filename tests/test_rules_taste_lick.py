import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, Observation(t=0, frame=0), [])]


@pytest.mark.parametrize("instruction", [
    'Taste the red block and wave hello.',
    'Wave while tasting the red block.',
    'Lick the ball and kick the ball.',
    'Grab the red block while licking it.',
    'Follow the line tasting the air.',
    'Carry the red block to the box while licking it.',
    'Look at the red block while tasting it.',
    'Never wave, taste the red block and grab it.',
    'Without tasting it, lick the ball and kick it.',
])
def test_taste_lick_instructions_plan_nothing(instruction):
    # No whitelist skill can express a taste/lick, so planning the rest
    # would report success for a movement that never happened.
    assert _plan(instruction) == []


@pytest.mark.parametrize("instruction,expected", [
    ('Walk to the red block.', ['walk_toward']),
    ('Walk to the red block without tasting it.', ['walk_toward']),
    ('Walk to the red block, do not lick it.', ['walk_toward']),
    ('Never lick the ball, wave hello.', ['wave']),
    ('Do not ever taste the red block, wave hello.', ['wave']),
    ('Stop licking the ball.', ['stop']),
    ('Cannot taste, wave hello.', ['wave']),
    ("Can't taste, wave hello.", ['wave']),
    ("Won't taste, wave hello.", ['wave']),
])
def test_controls_still_plan(instruction, expected):
    assert _plan(instruction) == expected
