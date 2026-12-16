"""A quoted ``--config ~/...`` path must resolve under $HOME, not a literal ``./~``."""

from bruhos.cli import _load_config


def test_load_config_expands_tilde(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / "bruhos.toml").write_text('[brain]\nname = "rules"\n')
    assert _load_config("~/bruhos.toml") == {"brain": {"name": "rules"}}


def test_load_config_relative_and_none_unchanged(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "cfg.toml").write_text('[trace]\nroot = "traces"\n')
    assert _load_config("cfg.toml") == {"trace": {"root": "traces"}}
    assert _load_config(None) == {}
