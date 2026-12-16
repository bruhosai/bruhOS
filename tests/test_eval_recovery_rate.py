"""A recovery that ends with the robot fallen again must not count as recovered."""

from bruhos.eval import runner
from bruhos.schemas import Episode, Step


def _recovery_step(index, fallen_after):
    return Step(
        index=index, t=float(index), call={"skill": "stand_up", "args": {}},
        outcome={"status": "ok", "detail": "recovered", "data": {}},
        obs_before={"imu": {"fallen": True}},
        obs_after={"imu": {"fallen": fallen_after}},
        kind="recovery",
    )


class _FakeBrain:
    name = "fake"


class _FakeRuntime:
    """Stands in for Runtime: the robot topples again after the first stand_up."""

    def __init__(self, body, brain, config=None):
        pass

    def run(self, instruction):
        ep = Episode(episode_id="ep", instruction=instruction, brain="fake",
                     body="sim", started_at=0.0, success=True)
        ep.steps = [_recovery_step(0, fallen_after=True),
                    _recovery_step(1, fallen_after=False)]
        return ep


def test_recovery_rate_cannot_exceed_one(monkeypatch):
    monkeypatch.setattr(runner, "Runtime", _FakeRuntime)
    report = runner.run_eval(
        lambda: _FakeBrain(),
        prompts=[{"text": "Stand up.", "expect": ["success"],
                  "world": {"fallen": True}}],
    )
    # One initial fall, two ok stand_up steps, only the second ends upright.
    assert report.results[0].falls == 1
    assert report.results[0].recovered == 1
    assert report.recovery_rate == 1.0
