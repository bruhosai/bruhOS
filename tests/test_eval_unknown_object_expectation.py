import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval
from bruhos.eval.runner import check
from bruhos.schemas import Episode
from bruhos.sim.kinematic import World


def _episode(success=True):
    ep = Episode("e", "x", "brain", "sim", 0.0)
    ep.success = success
    return ep


@pytest.mark.parametrize("expect", ["near:bxo", "facing:yellow_bal", "holding:red_blok"])
def test_unknown_object_expectation_is_an_eval_error(expect):
    # A typo'd object name can never pass (objects are never removed from
    # world.objects), so it is a prompt-set error like an unknown kind,
    # not a brain failure that silently lowers completion_rate.
    with pytest.raises(ValueError, match="unknown object"):
        check(expect, _episode(), World.tabletop())


def test_typo_prompt_does_not_silently_lower_completion_rate():
    with pytest.raises(ValueError, match="unknown object"):
        run_eval(RulesPlanner, prompts=[{"text": "Walk to the box.", "expect": ["near:bxo"]}])


def test_known_object_expectations_still_score():
    world = World.tabletop()
    assert check("facing:box", _episode(), world) is True
    assert check("near:box", _episode(), world) is False  # 0.9 m away, known object
    assert check("holding:red_block", _episode(), world) is False  # not holding it
    r = run_eval(RulesPlanner, prompts=[{"text": "Walk to the box.", "expect": ["near:box"]}])
    assert r.completion_rate == 1.0
