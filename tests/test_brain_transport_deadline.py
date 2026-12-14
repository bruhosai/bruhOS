"""The brain transport timeout bounds the whole response, not each recv.

A server trickling one byte at a time keeps resetting the socket timeout, so
``http_post(..., timeout=0.5)`` used to return only after the full body had
dripped in (6.6 s for 34 bytes at 0.2 s/byte). The planner must give up at
the deadline instead of hanging far past its configured timeout.
"""

import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from bruhos.brain.adapters.openai import http_post


def _serve(body: bytes, drip_s: float) -> ThreadingHTTPServer:
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            for i in range(len(body)):
                try:
                    self.wfile.write(body[i:i + 1])
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    return
                if drip_s:
                    time.sleep(drip_s)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    return srv


def test_slow_drip_response_hits_the_timeout_deadline():
    srv = _serve(b'{"choices": []}' + b" " * 15, drip_s=0.1)
    try:
        start = time.monotonic()
        with pytest.raises(TimeoutError):
            http_post(f"http://127.0.0.1:{srv.server_address[1]}/v1/chat/completions",
                      {"Content-Type": "application/json"}, b"{}", 0.5)
        assert time.monotonic() - start < 2.0
    finally:
        srv.shutdown()
        srv.server_close()


def test_fast_response_still_returns_whole_body():
    body = b'{"choices": [{"message": {"content": "{\\"plan\\": []}"}}]}'
    srv = _serve(body, drip_s=0)
    try:
        out = http_post(f"http://127.0.0.1:{srv.server_address[1]}/v1/chat/completions",
                        {"Content-Type": "application/json"}, b"{}", 5.0)
        assert out == body
    finally:
        srv.shutdown()
        srv.server_close()
