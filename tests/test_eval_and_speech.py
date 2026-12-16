import tomllib
from pathlib import Path

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import load_prompts, run_eval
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


@pytest.mark.parametrize("language", ["xx", "english", "e1"])
def test_unsupported_asr_language_code_is_refused_at_load(language):
    # These used to pass construction (with allow_non_english) and only fail
    # inside faster-whisper on the first transcribe() call.
    with pytest.raises(ValueError, match="unsupported ASR language code"):
        SpeechConfig(language=language, asr_model="base", allow_non_english=True)


@pytest.mark.parametrize("language", ["en", "zh", "id", "yue", "haw"])
def test_supported_asr_language_codes_are_accepted(language):
    cfg = SpeechConfig(language=language, asr_model="base", allow_non_english=True)
    assert cfg.language == language
