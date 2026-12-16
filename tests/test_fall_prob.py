"""fall_prob is a probability: values outside [0, 1] must be refused, not silently clamped
by the ``rng.random() < fall_prob`` comparison (5 = fall on every step, -1/NaN = never)."""

import pytest

from bruhos.cli import main
from bruhos.eval import run_eval
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


@pytest.mark.parametrize("bad", [5.0, 1.5, -0.05, -1.0, float("nan"), float("inf")])
def test_simbody_rejects_fall_prob_outside_unit_interval(bad):
    with pytest.raises(ValueError, match="fall_prob"):
        SimBody(fall_prob=bad)


@pytest.mark.parametrize("ok", [0.0, 0.05, 1.0])
def test_simbody_accepts_fall_prob_in_unit_interval(ok):
    assert SimBody(fall_prob=ok).fall_prob == ok


def test_run_eval_rejects_out_of_range_fall_prob():
    with pytest.raises(ValueError, match="fall_prob"):
        run_eval(RulesPlanner, fall_prob=5.0)


@pytest.mark.parametrize("argv", [["eval", "--fall-prob", "5"], ["run", "Wave hello.", "--fall-prob", "-1"]])
def test_cli_rejects_out_of_range_fall_prob(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
