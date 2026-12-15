from types import SimpleNamespace

import pytest

from bruhos.cli import main


def _config(tmp_path, language):
    path = tmp_path / "config.toml"
    path.write_text(
        f'[speech]\nlanguage = "{language}"\n\n[brain]\nname = "rules"\n'
    )
    return path


def test_eval_rejects_non_english_speech_config_like_run(tmp_path):
    with pytest.raises(ValueError, match="English-first"):
        main(["eval", "--config", str(_config(tmp_path, "zh"))])


def test_eval_accepts_english_speech_config(tmp_path, monkeypatch):
    report = SimpleNamespace(results=[], summary=lambda: {"prompts": 0})
    monkeypatch.setattr("bruhos.eval.run_eval", lambda *a, **kw: report)
    assert main(["eval", "--config", str(_config(tmp_path, "en"))]) == 0
