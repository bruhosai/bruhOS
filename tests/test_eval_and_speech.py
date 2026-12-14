import tomllib
from pathlib import Path

import pytest

import dataclasses

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import load_prompts, run_eval
from bruhos.eval.runner import check
from bruhos.schemas import Episode
from bruhos.sim.kinematic import World, WorldObject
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


def _failed_episode():
    return Episode(
        episode_id="e1",
        instruction="Wave hello.",
        brain="rules",
        body="sim",
        started_at=0.0,
        success=False,
        end_reason="grab failed: nothing in reach",
    )


def test_event_and_holding_require_episode_success():
    world = World(
        events=["wave"],
        holding=WorldObject("block", "red", 0.0, 0.0),
    )
    failed = _failed_episode()
    assert check("event:wave", failed, world) is False
    assert check("holding:red_block", failed, world) is False
    passed = dataclasses.replace(failed, success=True, end_reason="done")
    assert check("event:wave", passed, world) is True
    assert check("holding:red_block", passed, world) is True
