"""resume() is part of the Body contract Runtime.reset_stop() relies on.

Every in-tree body (sim, TonyPi, eliza bridge) implements resume() to clear
its halt latch, and Runtime.reset_stop() calls it -- but the Body interface
never declared it, so a new body written against the documented interface
(observe/act/halt/close) silently stayed halted after a stop: reset_stop()
probed with hasattr() and skipped the call. Declare resume() on Body (a
no-op default, like close()) and call it directly.
"""

from bruhos.body.base import Body
from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation


class MinimalBody(Body):
    """A body implementing only the documented interface."""

    def observe(self) -> Observation:
        return Observation(t=0.0, frame=1)

    def act(self, primitive: str) -> bool:
        return True

    def halt(self) -> None:
        pass


def test_body_interface_declares_resume():
    body = MinimalBody()
    assert callable(body.resume)
    body.resume()  # default no-op must not raise


def test_reset_stop_calls_body_resume():
    class TrackingBody(MinimalBody):
        resumed = False

        def resume(self) -> None:
            self.resumed = True

    body = TrackingBody()
    Runtime(body, RulesPlanner()).reset_stop()
    assert body.resumed
