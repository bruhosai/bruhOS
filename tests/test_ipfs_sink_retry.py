"""IpfsSink retries transient Kubo failures; the content-addressed add makes that safe."""

import json
import threading
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from bruhos.schemas import Episode
from bruhos.trace import sinks
from bruhos.trace.sinks import IpfsSink

EP = Episode("ep1", "wave", "rules", "sim", 0.0)


class Kubo:
    """Loopback stand-in answering with ``codes`` in order (last one repeats)."""

    def __init__(self, codes, retry_after=None):
        self.codes, self.retry_after, self.requests = codes, retry_after, []
        srv = self

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                n = int(self.headers.get("Content-Length") or 0)
                srv.requests.append(self.rfile.read(n))
                code = srv.codes[min(len(srv.requests) - 1, len(srv.codes) - 1)]
                out = json.dumps({"Hash": "bafytest"}).encode() if code == 200 else b"busy"
                self.send_response(code)
                if srv.retry_after is not None:
                    self.send_header("Retry-After", srv.retry_after)
                self.send_header("Content-Length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

            def log_message(self, *a):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


@pytest.fixture
def kubo():
    made = []

    def make(codes, **kw):
        made.append(Kubo(codes, **kw))
        return made[-1]

    yield make
    for k in made:
        k.close()


def test_transient_503_is_retried_until_the_pin_lands(kubo):
    node = kubo([503, 503, 200])
    assert IpfsSink(api=node.url, backoff_s=0).emit(EP) == {"cid": "bafytest"}
    assert len(node.requests) == 3
    assert len(set(node.requests)) == 1  # identical bytes: same CID, same pin


def test_429_is_retried(kubo):
    node = kubo([429, 200])
    assert IpfsSink(api=node.url, backoff_s=0).emit(EP) == {"cid": "bafytest"}
    assert len(node.requests) == 2


def test_non_retryable_4xx_is_not_retried(kubo):
    node = kubo([400, 200])
    with pytest.raises(urllib.error.HTTPError) as e:
        IpfsSink(api=node.url, backoff_s=0).emit(EP)
    assert e.value.code == 400 and len(node.requests) == 1


def test_attempts_are_bounded(kubo):
    node = kubo([503])
    with pytest.raises(urllib.error.HTTPError) as e:
        IpfsSink(api=node.url, attempts=2, backoff_s=0).emit(EP)
    assert e.value.code == 503 and len(node.requests) == 2


def test_retry_after_is_honoured_but_capped(kubo, monkeypatch):
    sleeps = []
    monkeypatch.setattr(sinks.time, "sleep", sleeps.append)
    node = kubo([503, 200], retry_after="120")
    assert IpfsSink(api=node.url, backoff_s=0.5, max_backoff_s=5.0).emit(EP) == {"cid": "bafytest"}
    assert sleeps == [5.0]  # not the node's 120 s: the dispatcher thread must not park


def test_attempts_must_be_positive():
    with pytest.raises(ValueError):
        IpfsSink(attempts=0)
