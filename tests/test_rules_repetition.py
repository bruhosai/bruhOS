from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def _plan(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, SimBody().observe(), [])]


def test_wave_twice_plans_two_waves():
    assert _plan("Wave twice.") == ["wave", "wave"]


def test_wave_three_times_plans_three_waves():
    assert _plan("Wave three times.") == ["wave"] * 3


def test_wave_digit_times_plans_that_many_waves():
    assert _plan("Wave 4 times.") == ["wave"] * 4


def test_kick_twice_plans_two_kicks():
    assert _plan("Kick twice.") == ["kick", "kick"]


def test_unbounded_repetition_is_no_plan_not_one_wave():
    assert _plan("Wave 100 times.") == []


def test_single_wave_unchanged():
    assert _plan("Wave hello.") == ["wave"]
    assert _plan("Wave once.") == ["wave"]


def test_wave_twice_episode_waves_twice():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Wave twice.")
    assert ep.success and body.world.events == ["wave", "wave"]


def test_wave_zero_times_is_no_plan():
    assert _plan("Wave zero times.") == []
