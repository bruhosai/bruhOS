import io
import sys

from bruhos import cli
from bruhos.speech import PrintTTS


def _ascii_stdout(monkeypatch):
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="ascii", errors="strict")
    monkeypatch.setattr(sys, "stdout", stream)
    return raw, stream


def test_print_tts_survives_non_utf8_stdout(monkeypatch):
    raw, stream = _ascii_stdout(monkeypatch)
    PrintTTS().say("café robot")
    stream.flush()
    assert raw.getvalue() == b"[bruh] caf? robot\n"


def test_cli_main_survives_non_utf8_stdout(monkeypatch):
    raw, stream = _ascii_stdout(monkeypatch)
    assert cli.main(["skills"]) == 0
    print("café robot")  # step details / prompt text may be non-ASCII
    stream.flush()
    assert b"caf? robot" in raw.getvalue()
