from bruhos.schemas import Episode
from bruhos.trace.sinks import Sink, SinkDispatcher


class NullSink(Sink):
    name = "null"

    def emit(self, ep):
        return {"ok": True}


def test_flush_after_close_returns():
    d = SinkDispatcher([NullSink()])
    d.submit(Episode(episode_id="e1", instruction="wave", brain="rules", body="sim",
                     started_at=0.0))
    assert d.flush(5)
    d.close()
    # The None sentinel close() queues must be task_done too, or join() in
    # flush() waits forever on a queue that will never drain further.
    assert d.flush(5)
