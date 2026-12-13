import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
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


class _ThenFails:
    """Brain that reaches the expected state, then fails a trailing skill."""

    name = "then-fails"
    version = "0"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)

    def replan(self, instruction, obs, catalog, history):
        return [SkillCall("grab")]


@pytest.mark.parametrize("plan,prompt", [
    ([SkillCall("wave"), SkillCall("grab")],
     {"text": "Wave hello.", "expect": ["event:wave"]}),
    ([SkillCall("walk_toward", {"target": "red_block"}), SkillCall("grab"), SkillCall("grab")],
     {"text": "Pick up the red block.", "expect": ["holding:red_block"]}),
])
def test_failed_episode_is_not_a_pass(plan, prompt):
    r = run_eval(lambda: _ThenFails(plan), prompts=[prompt])
    assert r.results[0].end_reason.endswith("failed: nothing in reach") or "hand full" in r.results[0].end_reason
    assert not r.results[0].passed
    assert r.completion_rate == 0.0
