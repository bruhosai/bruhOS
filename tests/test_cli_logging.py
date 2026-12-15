import logging

import pytest

from bruhos.cli import _configure_logging, main


@pytest.fixture(autouse=True)
def _restore_level():
    logger = logging.getLogger("bruhos")
    old = logger.level
    yield
    logger.setLevel(old)


def test_default_level_is_warning():
    assert _configure_logging({}) == logging.WARNING
    assert logging.getLogger("bruhos").level == logging.WARNING


def test_config_level_is_case_insensitive():
    assert _configure_logging({"logging": {"level": " error "}}) == logging.ERROR
    assert logging.getLogger("bruhos").level == logging.ERROR


def test_override_wins_over_config():
    cfg = {"logging": {"level": "ERROR"}}
    assert _configure_logging(cfg, "debug") == logging.DEBUG


@pytest.mark.parametrize("cfg", [
    {"logging": {"level": "bogus"}},
    {"logging": {"level": ""}},
    {"logging": {"level": 10}},
    {"logging": {"level": True}},
    {"logging": "ERROR"},
])
def test_invalid_logging_config_rejected(cfg):
    with pytest.raises(SystemExit, match="invalid"):
        _configure_logging(cfg)


def test_run_rejects_bogus_config_level_before_running(tmp_path):
    cfg = tmp_path / "cfg.toml"
    cfg.write_text('[logging]\nlevel = "bogus"\n')
    with pytest.raises(SystemExit, match="invalid logging level 'bogus'"):
        main(["run", "Wave hello.", "--config", str(cfg),
              "--traces", str(tmp_path / "traces")])
    assert not (tmp_path / "traces").exists()


def test_run_accepts_log_level_flag(tmp_path):
    assert main(["run", "Wave hello.", "--log-level", "error",
                 "--traces", str(tmp_path / "traces")]) == 0
    assert logging.getLogger("bruhos").level == logging.ERROR
