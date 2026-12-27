from bruhos.cli import _brain


def test_brain_override_does_not_inherit_other_brains_config_kwargs():
    # configs/tonypi_pro.toml shape: [brain] name="qwen_vl" with base_url/model.
    # Overriding on the CLI (--brain groot_s2) must not pass qwen_vl's kwargs
    # to GR00TS2Planner, which rejects them with TypeError.
    cfg = {"brain": {"name": "qwen_vl",
                     "base_url": "http://192.168.1.50:8000/v1",
                     "model": "Qwen/Qwen2.5-VL-7B-Instruct"}}
    brain = _brain("groot_s2", cfg)
    assert brain.name == "groot_s2"


def test_brain_config_kwargs_still_apply_without_override():
    cfg = {"brain": {"name": "openai", "model": "some-model"}}
    brain = _brain(None, cfg)
    assert brain.name == "openai"
    assert brain.model == "some-model"


def test_brain_config_kwargs_still_apply_when_override_matches_config():
    cfg = {"brain": {"name": "openai", "model": "some-model"}}
    brain = _brain("openai", cfg)
    assert brain.name == "openai"
    assert brain.model == "some-model"
