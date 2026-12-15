"""A --config the operator mistyped must be a clean CLI error, not a traceback.

`bruhos run --config typo.toml` and a malformed TOML file both used to escape
`_load_config` as raw FileNotFoundError / TOMLDecodeError tracebacks, even
though the config path is operator input the CLI can name in one line (the
same way `_body` already reports an unknown body via SystemExit).
"""

import pytest

from bruhos.cli import main


def test_missing_config_is_a_clean_error(tmp_path):
    missing = tmp_path / "typo.toml"
    with pytest.raises(SystemExit) as exc:
        main(["run", "Wave hello.", "--config", str(missing)])
    assert str(missing) in str(exc.value)


def test_malformed_config_is_a_clean_error(tmp_path):
    bad = tmp_path / "bad.toml"
    bad.write_text("[brain\n")
    with pytest.raises(SystemExit) as exc:
        main(["eval", "--config", str(bad)])
    assert str(bad) in str(exc.value)


def test_directory_config_is_a_clean_error(tmp_path):
    with pytest.raises(SystemExit) as exc:
        main(["run", "Wave hello.", "--config", str(tmp_path)])
    assert str(tmp_path) in str(exc.value)


def test_valid_config_still_runs(tmp_path):
    cfg = tmp_path / "ok.toml"
    cfg.write_text('[brain]\nname = "rules"\n')
    assert main(["run", "Wave hello.", "--config", str(cfg),
                 "--traces", str(tmp_path / "traces")]) == 0


def test_non_utf8_config_is_a_clean_error(tmp_path):
    bad = tmp_path / "binary.toml"
    bad.write_bytes(b"\xff\xfe[brain]\n")
    with pytest.raises(SystemExit) as exc:
        main(["eval", "--config", str(bad)])
    assert str(bad) in str(exc.value)
