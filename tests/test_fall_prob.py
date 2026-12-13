"""fall_prob is a probability: out-of-range values are refused, not clamped.

Regression tests for bruhosai/bruhOS#804: `SimBody` used to store any float,
so `--fall-prob 5` fell on effectively every step and `--fall-prob -0.05`
(or `nan`) never fell at all, while the eval summary still looked real.
"""

import pytest

from bruhos.cli import _probability, main
from bruhos.sim.kinematic import SimBody


@pytest.mark.parametrize("bad", [5.0, -0.05, float("nan"), float("inf"), float("-inf")])
def test_sim_body_rejects_out_of_range_fall_prob(bad):
    with pytest.raises(ValueError, match=r"fall_prob must be a probability"):
        SimBody(fall_prob=bad)


@pytest.mark.parametrize("good", [0.0, 0.05, 1.0])
def test_sim_body_accepts_probabilities(good):
    assert SimBody(fall_prob=good).fall_prob == good


@pytest.mark.parametrize("bad", ["5", "-0.05", "nan", "inf", "abc"])
def test_probability_type_rejects_out_of_range(bad):
    with pytest.raises(Exception, match=r"must be a probability in \[0, 1\]"):
        _probability(bad)


@pytest.mark.parametrize("good", ["0", "0.05", "1", "1.0"])
def test_probability_type_accepts_probabilities(good):
    assert _probability(good) == float(good)


def test_cli_eval_rejects_fall_prob_5(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["eval", "--fall-prob", "5"])
    assert exc.value.code == 2
    assert "must be a probability in [0, 1], got '5'" in capsys.readouterr().err


def test_cli_run_rejects_fall_prob_nan(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["run", "Wave hello.", "--fall-prob", "nan"])
    assert exc.value.code == 2
    assert "must be a probability in [0, 1], got 'nan'" in capsys.readouterr().err
