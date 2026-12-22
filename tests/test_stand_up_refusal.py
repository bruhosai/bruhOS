"""stand_up must not report recovery for a primitive the body refused to run."""

from bruhos.body.base import Body
from bruhos.schemas import Imu, LineReading, Observation, SkillCall, Status
from bruhos.sim import SimBody, World
from bruhos.skills import SkillContext, run_skill


class FallenRefusingBody(Body):
    """Starts fallen and lets tests control act() refusal and post-act IMU readings."""

    name = "fallen_refusing"
    turn_step_deg = 15.0

    def __init__(self, *, refuse=(), fell_forward=True, clear_fall_after_first_observe=False):
        self.refuse = set(refuse)
        self.fell_forward = fell_forward
        self.clear_fall_after_first_observe = clear_fall_after_first_observe
        self.fallen = True
        self.acts: list[str] = []
        self.halted = False
        self.stop_after_act = False
        self._observes = 0

    def observe(self):
        self._observes += 1
        if self.clear_fall_after_first_observe and self._observes > 1:
            self.fallen = False
        return Observation(
            t=0.0,
            frame=self._observes,
            objects=[],
            imu=Imu(fallen=self.fallen, fell_forward=self.fell_forward if self.fallen else None),
            line=LineReading(visible=False, offset=0.0),
        )

    def act(self, primitive):
        self.acts.append(primitive)
        if self.stop_after_act:
            self.halted = True
        if primitive in self.refuse or self.halted:
            return False
        self.fallen = False
        return True

    def halt(self):
        self.halted = True


def _stand_up(body, **ctx_kwargs):
    return run_skill(SkillContext(body, **ctx_kwargs), SkillCall("stand_up"))


def test_stand_up_does_not_credit_a_refused_primitive_when_imu_clears():
    body = FallenRefusingBody(
        refuse={"stand_up_front", "stand_up_back"},
        fell_forward=True,
        clear_fall_after_first_observe=True,
    )
    out = _stand_up(body)
    assert out.status is Status.FAILED
    assert "body could not run" in out.detail
    assert body.acts == ["stand_up_front", "stand_up_back"]


def test_stand_up_reports_body_refusal_when_both_primitives_are_refused():
    body = FallenRefusingBody(refuse={"stand_up_front", "stand_up_back"}, fell_forward=True)
    out = _stand_up(body)
    assert out.status is Status.FAILED
    assert "body could not run" in out.detail
    assert "stand_up_front" in out.detail and "stand_up_back" in out.detail


def test_stand_up_falls_back_to_opposite_direction_when_first_is_refused():
    body = SimBody(World(fallen=True, fell_forward=False))
    # Force an ambiguous IMU direction on the first observation by using FallenRefusingBody
    ambiguous = FallenRefusingBody(refuse={"stand_up_front"}, fell_forward=None)
    out = _stand_up(ambiguous)
    assert out.status is Status.OK
    assert out.data == {"via": "stand_up_back"}
    assert ambiguous.acts == ["stand_up_front", "stand_up_back"]

    # SimBody normal recovery still succeeds via the matching direction.
    sim_out = _stand_up(body)
    assert sim_out.status is Status.OK
    assert sim_out.data == {"via": "stand_up_back"}


def test_stand_up_reports_stopped_when_refusal_coincides_with_stop():
    body = FallenRefusingBody(refuse={"stand_up_front"}, fell_forward=True)
    body.stop_after_act = True
    out = _stand_up(body, should_stop=lambda: body.halted)
    assert out.status is Status.STOPPED
    assert body.acts == ["stand_up_front"]


def test_stand_up_reports_could_not_stand_up_when_executed_primitives_fail_physically():
    class SlippingBody(FallenRefusingBody):
        def act(self, primitive):
            self.acts.append(primitive)
            return True  # body executed the primitive, but robot stays fallen

    body = SlippingBody(fell_forward=True)
    out = _stand_up(body)
    assert out.status is Status.FAILED
    assert out.detail == "could not stand up"
    assert body.acts == ["stand_up_front", "stand_up_back"]
