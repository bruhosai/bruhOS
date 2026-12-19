"""Ctrl-C must stop the dashboard even while a client connection is idle.

A client that connects and never sends a request pins its handler thread in
readline(). ThreadingHTTPServer defaults to non-daemon handler threads with
block_on_close=True, so server_close() (run by the ``with`` block in serve()
after KeyboardInterrupt) joins that thread and the console hangs forever
instead of exiting. The dashboard server must not let a stalled, read-only
handler thread block shutdown.
"""

import socket
import threading

from bruhos.dashboard import make_server


def test_shutdown_does_not_wait_for_idle_client(tmp_path):
    server = make_server(tmp_path, 0)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    idle = socket.create_connection(("127.0.0.1", server.server_port), timeout=5)
    try:
        closer = threading.Thread(
            target=lambda: (server.shutdown(), server.server_close()), daemon=True)
        closer.start()
        closer.join(5)
        assert not closer.is_alive(), "shutdown waited for the idle client"
    finally:
        idle.close()
        worker.join(5)
