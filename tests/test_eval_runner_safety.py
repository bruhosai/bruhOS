import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval.runner import check, run_eval
from bruhos.schemas import Episode
from bruhos.sim.kinematic import World


def test_run_eval_respects_explicit_empty_prompt_list():
    report = run_eval(RulesPlanner, prompts=[])
    assert report.results == []
    assert report.completion_rate == 0.0
    assert report.recovery_rate is None


def test_run_eval_rejects_unknown_world_override_key():
    bad_prompts = [{"text": "Wave.", "expect": ["success"], "world": {"falen_typo": True}}]
    with pytest.raises(ValueError, match="unknown World override"):
        run_eval(RulesPlanner, prompts=bad_prompts)


@pytest.mark.parametrize("bad_expect", ["event:", "holding:", "near:", "facing:", "near", "success:extra", "stopped:1", "no_plan:x"])
def test_check_rejects_malformed_expectation_strings(bad_expect):
    ep = Episode(episode_id="ep1", instruction="Wave.", brain="rules", body="sim", started_at=0.0, success=True)
    world = World.tabletop()
    with pytest.raises(ValueError):
        check(bad_expect, ep, world)
