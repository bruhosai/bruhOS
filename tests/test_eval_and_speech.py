import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import EvalReport, PromptResult, load_prompts, run_eval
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


def test_summary_rates_do_not_round_across_zero_or_one():
    passed = PromptResult("x", True, "completed", [], falls=1, recovered=1)
    failed = PromptResult("y", False, "failed", [], falls=1, recovered=0)
    almost = EvalReport("rules", 0.0, 0, [passed] * 9999 + [failed]).summary()
    assert almost["passed"] == 9999 and almost["prompts"] == 10000
    assert almost["completion_rate"] == 0.999
    assert almost["recovery_rate"] == 0.999
    barely = EvalReport("rules", 0.0, 0, [passed] + [failed] * 9999).summary()
    assert barely["completion_rate"] == 0.001
    perfect = EvalReport("rules", 0.0, 0, [passed] * 20).summary()
    assert perfect["completion_rate"] == 1.0
    assert perfect["recovery_rate"] == 1.0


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
