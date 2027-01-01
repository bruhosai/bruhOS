import threading
import time

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.brain.base import Planner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall
from bruhos.sim.kinematic import SimBody, World
from bruhos.trace import Sink, SinkDispatcher


class FixedPlanner(Planner):
    name = "fixed"

    def __init__(self, plan):
        self._plan = plan

    def plan(self, instruction, obs, catalog):
        return list(self._plan)


def test_put_red_in_box():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Put the red one in the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events
    assert [c["skill"] for c in ep.plan] == ["detect", "walk_toward", "grab", "walk_toward", "release"]


def test_fall_mid_skill_recovers_and_resumes():
    body = SimBody(falls_at={4})
    ep = Runtime(body, RulesPlanner()).run("Put the red one in the box.")
    assert ep.falls == 1 and ep.recoveries == 1
    kinds = [s.kind for s in ep.steps]
    assert "recovery" in kinds
    resumed = ep.steps[kinds.index("recovery") + 1]
    assert resumed.call == ep.steps[kinds.index("recovery") - 1].call
    assert ep.success and "in_box:red_block" in body.world.events


def test_unregistered_skill_from_brain_never_reaches_body():
    body = SimBody()
    ep = Runtime(body, FixedPlanner([SkillCall("wave"), SkillCall("moonwalk")])).run("Dance.")
    assert not ep.success
    assert ep.steps[0].kind == "rejected"
    assert "wave" not in body.world.events


def test_stop_preempts_running_skill():
    class SlowBody(SimBody):
        def act(self, primitive):
            time.sleep(0.01)
            return super().act(primitive)

    body = SlowBody(World(objects=[]))          # nothing to find: detect scans until stopped
    rt = Runtime(body, FixedPlanner([SkillCall("detect", {"target": "red_block"})]))
    threading.Timer(0.05, rt.stop).start()
    t0 = time.monotonic()
    ep = rt.run("Find the red block.")
    assert time.monotonic() - t0 < 1.0
    assert ep.end_reason == "stopped" or ep.steps[-1].outcome["status"] in {"stopped", "failed"}
    assert body._halted.is_set()


def test_slow_sink_does_not_block_control_loop():
    class SlowSink(Sink):
        name = "slow"

        def emit(self, ep):
            time.sleep(2.0)
            return {}

    d = SinkDispatcher([SlowSink()])
    t0 = time.monotonic()
    ep = Runtime(SimBody(), RulesPlanner(), d).run("Wave hello.")
    assert ep.success
    assert time.monotonic() - t0 < 0.5


def test_failed_sink_does_not_crash():
    class BadSink(Sink):
        name = "bad"

        def emit(self, ep):
            raise RuntimeError("chain down")

    d = SinkDispatcher([BadSink()])
    ep = Runtime(SimBody(), RulesPlanner(), d).run("Wave hello.")
    assert d.flush(2)
    assert ep.success and d.receipts[0][2].startswith("error")


def test_sink_dispatcher_flush_after_close_returns_once_drained():
    import pytest

    class FastSink(Sink):
        name = "fast"

        def emit(self, ep):
            return {"ok": True}

    d = SinkDispatcher([FastSink()])
    ep = Runtime(SimBody(), RulesPlanner(), d).run("Wave hello.")
    d.close()
    t0 = time.monotonic()
    assert d.flush(2)
    assert time.monotonic() - t0 < 1.0
    assert ep.success and d.receipts[0][2] == {"ok": True}
    with pytest.raises(RuntimeError, match="closed"):
        d.submit(ep)


def test_sink_dispatcher_concurrent_close_and_submit_race():
    class FastSink(Sink):
        name = "fast"

        def emit(self, ep):
            return {"ok": True}

    for _ in range(50):
        d = SinkDispatcher([FastSink()])
        ep = Runtime(SimBody(), RulesPlanner()).run("Wave hello.")
        barrier = threading.Barrier(9)
        accepted = []

        def submit():
            barrier.wait()
            try:
                d.submit(ep)
                accepted.append(ep.episode_id)
            except RuntimeError:
                pass

        def close():
            barrier.wait()
            d.close()

        threads = [threading.Thread(target=submit) for _ in range(4)]
        threads += [threading.Thread(target=close) for _ in range(4)]
        for t in threads:
            t.start()
        barrier.wait()
        for t in threads:
            t.join()
        # Every accepted episode must be emitted (none enqueued after the
        # sentinel), duplicate close() must not leave a second sentinel,
        # and flush() must drain instead of wedging on unfinished_tasks.
        assert d.flush(2)
        assert len(d.receipts) == len(accepted)


def test_sink_dispatcher_submit_delayed_past_close_is_not_lost():
    # Deterministic version of the submit()/close() race: delay the episode
    # enqueue (as if the submitting thread was descheduled after its closed
    # check) while close() runs. The episode must not land after the None
    # sentinel, where it would never emit and flush() would wedge forever.
    class FastSink(Sink):
        name = "fast"

        def emit(self, ep):
            return {"ok": True}

    d = SinkDispatcher([FastSink()])
    ep = Runtime(SimBody(), RulesPlanner()).run("Wave hello.")
    real_put = d._q.put
    entered = threading.Event()

    def slow_put(item):
        if item is not None:
            entered.set()
            time.sleep(0.05)
        real_put(item)

    d._q.put = slow_put
    t = threading.Thread(target=d.submit, args=(ep,))
    t.start()
    # Handshake, not a fixed sleep: close() must run only once submit() is
    # inside the delayed enqueue, otherwise close() can legitimately win
    # and reject the submission this test expects to be received.
    assert entered.wait(2)
    d.close()
    t.join()
    assert d.flush(2)
    assert len(d.receipts) == 1


def test_out_of_scope_instruction_has_no_plan():
    ep = Runtime(SimBody(), RulesPlanner()).run("Do a backflip.")
    assert not ep.success and ep.end_reason == "no plan for instruction"
