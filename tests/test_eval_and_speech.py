import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import load_prompts, run_eval
from bruhos.eval.runner import _prompt_seed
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


def test_prompt_seeds_do_not_collide_across_eval_seeds():
    # seed * 1000 + index gave 1000 for both (seed=0, prompt 1000) and
    # (seed=1, prompt 0), replaying one fall sequence for two configs.
    assert _prompt_seed(0, 1000) != _prompt_seed(1, 0)
    assert _prompt_seed(-1, 1000) != _prompt_seed(0, 0)
    # Derivation stays deterministic for a fixed (seed, index) pair.
    assert _prompt_seed(7, 3) == _prompt_seed(7, 3)
    assert len({_prompt_seed(0, i) for i in range(2000)}) == 2000
