from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody, World


def test_episode_starting_fallen_counts_the_fall_it_recovers_from():
    world = World.tabletop()
    world.fallen, world.fell_forward = True, False
    ep = Runtime(SimBody(world), RulesPlanner()).run("Stand up.")
    assert ep.success
    assert ep.falls == 1
    assert ep.recoveries == 1
    assert ep.header()["falls"] == 1


def test_eval_does_not_double_count_the_initial_fall():
    report = run_eval(RulesPlanner, prompts=[{
        "text": "Stand up.",
        "expect": ["event:stood_up", "success"],
        "world": {"fallen": True, "fell_forward": False},
    }])
    assert report.results[0].passed
    assert report.results[0].falls == 1
    assert report.results[0].recovered == 1
