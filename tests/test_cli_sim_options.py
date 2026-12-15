import pytest

from bruhos.cli import main


@pytest.mark.parametrize("flag", [["--fall-prob", "0.9"], ["--seed", "42"],
                                  ["--fall-prob", "0"], ["--seed", "0"]])
@pytest.mark.parametrize("body", ["tonypi", "eliza"])
def test_run_rejects_sim_only_options_for_other_bodies(body, flag):
    with pytest.raises(SystemExit, match="only apply to --body sim"):
        main(["run", "wave", "--body", body, *flag])


def test_run_sim_defaults_still_work(tmp_path):
    assert main(["run", "wave", "--traces", str(tmp_path)]) == 0


def test_run_sim_accepts_explicit_options(tmp_path):
    assert main(["run", "wave", "--fall-prob", "0", "--seed", "0",
                 "--traces", str(tmp_path)]) == 0
