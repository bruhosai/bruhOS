"""A dashboard port that cannot be bound is a CLI error, not a traceback.

On base, starting ``bruhos dashboard`` on a port already in use (the
common case: a second dashboard, or another local service on 8765) died
with a raw ``OSError: [Errno 98] Address already in use`` traceback
through socketserver. The user only needs the port and the reason.
"""

import socket

from bruhos.cli import main


def test_dashboard_port_in_use_is_clean_error(capsys):
    with socket.socket() as held:
        held.bind(("127.0.0.1", 0))
        held.listen(1)
        port = held.getsockname()[1]
        assert main(["dashboard", "--port", str(port)]) == 1
    err = capsys.readouterr().err
    assert str(port) in err
    assert "Traceback" not in err
