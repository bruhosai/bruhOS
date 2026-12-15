import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.brain.base import Planner
from bruhos.eval import load_prompts, run_eval
from bruhos.schemas import SkillCall
from bruhos.speech import SpeechConfig

ROOT = Path(__file__).resolve().parents[1]


def test_prompt_set_is_20_english_prompts():
    prompts = load_prompts()
    assert len(prompts) == 20
    assert all(p["text"].isascii() for p in prompts)


def test_rules_baseline_on_sim():
    r = run_eval(RulesPlanner)
    assert len(r.results) == 20
    assert r.completion_rate == 1.0, [x for x in r.results if not x.passed]


def test_stand_up_prompt_requires_a_planned_stand_up():
    # The runtime auto-recovers from the staged fall before the plan runs, so
    # event:stood_up + success alone pass a brain that only waves. The prompt
    # must also require a planned stand_up skill step.
    class WavePlanner(Planner):
        name = "wave-only"

        def plan(self, instruction, obs, catalog):
            return [SkillCall("wave")]

    prompts = [p for p in load_prompts() if p["text"] == "Stand up."]
    r = run_eval(WavePlanner, prompts=prompts)
    assert not r.results[0].passed
    assert r.results[0].failed_checks == ["skill:stand_up"]
    assert run_eval(RulesPlanner, prompts=prompts).results[0].passed


def test_recovery_reported_separately():
    r = run_eval(RulesPlanner, fall_prob=0.05, seed=1)
    s = r.summary()
    assert s["falls"] > 0 and s["recovery_rate"] is not None
    assert 0 <= s["completion_rate"] <= 1


def test_english_is_default():
    assert SpeechConfig().language == "en"


def test_chinese_asr_default_is_refused():
    with pytest.raises(ValueError):
        SpeechConfig(language="zh")


@pytest.mark.parametrize("cfg", sorted((ROOT / "configs").glob("*.toml")))
def test_shipped_configs_are_english(cfg):
    with open(cfg, "rb") as f:
        speech = tomllib.load(f)["speech"]
    SpeechConfig(**speech)
    assert speech["language"] == "en"
