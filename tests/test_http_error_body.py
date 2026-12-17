"""A brain server's HTTP error body carries the actual diagnosis (unknown model,
context length, bad request shape). http_post must surface it instead of leaving
the episode with a bare "HTTP Error 400: Bad Request" — without ever echoing the
Authorization credential back into the error (and from there into the trace).
"""

import json
import threading
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from bruhos.brain.adapters.openai import http_post

TOKEN = "sekret123"


def _serve_error(body: bytes, code: int = 400) -> ThreadingHTTPServer:
    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def _post(srv):
    return http_post(
        f"http://127.0.0.1:{srv.server_address[1]}/v1/chat/completions",
        {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        b'{"model": "nope-9000"}', 5)


def test_http_error_surfaces_server_detail_without_the_credential():
    body = json.dumps({"error": {"message":
                                  f"model 'nope-9000' not found; key echo: Bearer {TOKEN}"}}).encode()
    srv = _serve_error(body)
    try:
        with pytest.raises(urllib.error.HTTPError) as e:
            _post(srv)
    finally:
        srv.shutdown()
        srv.server_close()
    assert e.value.code == 400
    assert "nope-9000" in str(e.value)
    assert TOKEN not in str(e.value)


def test_http_error_with_empty_body_still_raises_plain_http_error():
    srv = _serve_error(b"", code=500)
    try:
        with pytest.raises(urllib.error.HTTPError) as e:
            _post(srv)
    finally:
        srv.shutdown()
        srv.server_close()
    assert e.value.code == 500
