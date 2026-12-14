import pytest

from bruhos.cli import _load_config


@pytest.mark.parametrize("text,section", [
    ('brain = "rules"\n', "brain"),
    ('speech = "en"\n', "speech"),
    ('trace = "traces"\n', "trace"),
    ('body = "tonypi"\n', "body"),
    ('actions = ["wave"]\n', "actions"),
    ("walk = 1\n", "walk"),
])
def test_a_section_written_as_a_value_is_a_clean_error(tmp_path, text, section):
    # `brain = "rules"` instead of a [brain] table used to crash deep in cmd_run
    # (ValueError/TypeError/AttributeError), after the hardware body was opened.
    path = tmp_path / "bruhos.toml"
    path.write_text(text)
    with pytest.raises(SystemExit, match=rf"\[{section}\] must be a table"):
        _load_config(str(path))


def test_a_config_of_tables_still_loads(tmp_path):
    path = tmp_path / "bruhos.toml"
    path.write_text('[brain]\nname = "rules"\n\n[trace]\nroot = "traces"\nsinks = ["local"]\n')
    cfg = _load_config(str(path))
    assert cfg == {"brain": {"name": "rules"}, "trace": {"root": "traces", "sinks": ["local"]}}
