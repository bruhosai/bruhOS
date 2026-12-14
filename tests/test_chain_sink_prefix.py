from bruhos.schemas import Episode
from bruhos.trace.sinks import ChainSink


def _ep(root):
    return Episode(episode_id="e1", instruction="wave", brain="rules", body="sim",
                   started_at=0.0, trace_root=root)


def test_anchor_payload_does_not_double_0x_prefix():
    assert ChainSink.anchor_payload(_ep("0xabc"))["trace_root"] == "0xabc"
    assert ChainSink.anchor_payload(_ep("0Xabc"))["trace_root"] == "0xabc"
    assert ChainSink.anchor_payload(_ep("abc"))["trace_root"] == "0xabc"
