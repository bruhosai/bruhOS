"""An unknown brain name is a usage error, not a traceback.

``--body`` already restricts its value with argparse ``choices``, but
``--brain`` accepted any string: ``bruhos run "..." --brain bogus`` (and the
same typo under ``[brain]`` in a config file, or on ``bruhos eval``) crashed
with an uncaught ``ValueError`` traceback from ``make_planner`` instead of
the clean usage error every other bad CLI value gets.
"""

import pytest

from bruhos.cli import _brain, main


@pytest.mark.parametrize("argv", [
    ["run", "Wave hello.", "--brain", "bogus"],
    ["eval", "--brain", "bogus"],
])
def test_unknown_brain_flag_is_a_usage_error(argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "invalid choice" in capsys.readouterr().err


def test_unknown_brain_in_config_is_a_clean_error():
    with pytest.raises(SystemExit, match="unknown brain 'bogus'"):
        _brain(None, {"brain": {"name": "bogus"}})


def test_known_brain_still_resolves():
    assert _brain("rules", {}).name == "rules"
    assert _brain(None, {"brain": {"name": "rules"}}).name == "rules"
