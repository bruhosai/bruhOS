"""SinkDispatcher must own its sink list.

The dispatcher stores the caller's list by reference, so clearing or
appending to that list after construction silently changes which sinks
receive later episodes -- a queued trace can go to no sink at all even
though the dispatcher was built with one.
"""

from bruhos.schemas import Episode
from bruhos.trace.sinks import Sink, SinkDispatcher


class _StubSink(Sink):
    name = "stub"

    def __init__(self):
        self.seen = []

    def emit(self, ep):
        self.seen.append(ep.episode_id)
        return {"episode_id": ep.episode_id}


def test_dispatcher_keeps_its_sinks_when_caller_clears_the_list():
    stub = _StubSink()
    sinks = [stub]
    dispatcher = SinkDispatcher(sinks)
    sinks.clear()
    assert dispatcher.sinks == [stub]
    ep = Episode(episode_id="ep1", instruction="Wave.", brain="rules",
                 body="sim", started_at=0.0)
    dispatcher.submit(ep)
    assert dispatcher.flush(2)
    assert stub.seen == ["ep1"]
    dispatcher.close()
