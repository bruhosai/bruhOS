"""A repeated single-value CLI option must be a usage error, not last-wins.

On base, ``bruhos run ... --body tonypi --body sim --config missing.toml
--config real.toml`` silently ran the simulator with the second config and
reported success: argparse kept only the last value of each option. The
reverse order silently selects hardware over an earlier ``--body sim``.
"""

import pytest

from bruhos.cli import main


@pytest.mark.parametrize("argv", [
    ["run", "Wave hello.", "--body", "sim", "--body", "tonypi"],
    ["run", "Wave hello.", "--body=sim", "--bod", "sim"],
    ["run", "Wave hello.", "--config", "a.toml", "--config", "b.toml"],
    ["run", "Wave hello.", "--seed", "1", "--seed", "1"],
    ["eval", "--fall-prob", "0.1", "--fall-prob", "0.2"],
    ["dashboard", "--port", "8765", "--port", "8766"],
])
def test_repeated_option_is_usage_error(argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "given more than once" in capsys.readouterr().err


def test_single_options_still_run(tmp_path):
    assert main(["run", "Wave hello.", "--body", "sim",
                 "--traces", str(tmp_path)]) == 0
