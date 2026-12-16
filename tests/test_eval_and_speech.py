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


def test_rules_bare_grab_and_detect_plan_the_no_arg_skill():
    # grab takes no args and detect's target is optional, so the bare verbs are
    # complete instructions (like bare kick/wave/release), not no-plan refusals.
    from bruhos.schemas import Observation

    obs = Observation(t=0.0, frame=1)
    planner = RulesPlanner()
    for instruction, skill in [("Grab.", "grab"), ("Pick up.", "grab"),
                               ("Detect.", "detect"), ("Search.", "detect")]:
        plan = planner.plan(instruction, obs, [])
        assert [(c.skill, c.args) for c in plan] == [(skill, {})], instruction
    # A named target still walks to it first / scans for it.
    plan = planner.plan("Grab the red block.", obs, [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]
    plan = planner.plan("Detect the red block.", obs, [])
    assert [(c.skill, c.args) for c in plan] == [("detect", {"target": "red_block"})]
    # Pronoun forms are still bare; an unrecognised named target is not --
    # it must stay no-plan instead of a blind grab / targetless scan.
    for instruction, skill in [("Grab it.", "grab"), ("Pick it up please.", "grab"),
                               ("Search for it.", "detect")]:
        plan = planner.plan(instruction, obs, [])
        assert [(c.skill, c.args) for c in plan] == [(skill, {})], instruction
    for instruction in ("Grab the spoon.", "Pick up the cup.", "Search for my keys."):
        assert planner.plan(instruction, obs, []) == [], instruction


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
