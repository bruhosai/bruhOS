"""Abbreviated CLI options must be usage errors, not silently accepted.

argparse accepts unambiguous long-option prefixes by default, so
``bruhos run "Wave hello." --bod tonypi`` selected the hardware body and
``--vers`` printed the version, even though neither spelling is documented.
A prefix that is unambiguous today can also change meaning when a new
option is added. Only the documented spellings should parse.
"""

import pytest

from bruhos.cli import main


@pytest.mark.parametrize("argv", [
    ["--vers"],
    ["run", "Wave hello.", "--bod", "tonypi"],
    ["run", "Wave hello.", "--bra", "rules"],
    ["run", "Wave hello.", "--fall", "0.1"],
    ["eval", "--see", "1"],
    ["dashboard", "--por", "8765"],
    ["verify", "traces/x", "--hel"],
])
def test_abbreviated_option_is_usage_error(argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "usage:" in capsys.readouterr().err


def test_documented_spellings_still_parse(tmp_path):
    assert main(["run", "Wave hello.", "--body", "sim",
                 "--traces", str(tmp_path)]) == 0
    assert main(["skills"]) == 0
