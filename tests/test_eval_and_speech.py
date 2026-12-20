import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import load_prompts, run_eval
from bruhos.schemas import Observation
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


@pytest.mark.parametrize("instruction", [
    "Don't drop it.",
    "Do not kick the ball.",
    "Don't stop.",
    "Never wave.",
    "Do not put the red block in the box.",
    "Dont grab the blue one.",
])
def test_negated_instruction_is_not_executed_as_its_positive(instruction):
    assert RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), []) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Drop it.", ["release"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Stop.", ["stop"]),
    ("Put the red one in the box.", ["detect", "walk_toward", "grab", "walk_toward", "release"]),
])
def test_positive_instruction_still_plans(instruction, skills):
    plan = RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])
    assert [c.skill for c in plan] == skills
