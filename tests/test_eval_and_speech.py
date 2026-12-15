import json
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


def test_summary_json_identifies_failed_prompts():
    r = EvalReport("rules", 0.0, 0, [
        PromptResult("Wave hello.", True, "completed", ["wave"], 0, 0),
        PromptResult("Kick the ball.", False, "kick failed", ["kick"], 1, 0,
                     ["event:kicked:yellow_ball"]),
    ])
    s = json.loads(json.dumps(r.summary()))
    assert s["passed"] == 1 and s["prompts"] == 2
    failed = [x for x in s["results"] if not x["passed"]]
    assert failed == [{"text": "Kick the ball.", "passed": False,
                       "end_reason": "kick failed", "plan": ["kick"], "falls": 1,
                       "recovered": 0, "failed_checks": ["event:kicked:yellow_ball"]}]
    # Serialized results are copies: mutating them must not rewrite the report.
    s["results"][1]["plan"].append("wave")
    assert r.results[1].plan == ["kick"]
