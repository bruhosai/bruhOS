"""Piping CLI output into a reader that closes early must not traceback.

`bruhos skills | head -1` (likewise eval/run/lerobot output, or --help) closes
the read end of the pipe while the CLI is still printing. On base, print()
raises BrokenPipeError out of main(), so the user gets a traceback and a
second "Exception ignored" BrokenPipeError from the shutdown flush instead
of the conventional quiet 128 + SIGPIPE exit.
"""

import sys

from bruhos import cli


class _BrokenStdout:
    def write(self, text):
        raise BrokenPipeError(32, "Broken pipe")

    def flush(self):
        raise BrokenPipeError(32, "Broken pipe")

    def fileno(self):
        return 1


def _break_stdout(monkeypatch):
    monkeypatch.setattr(sys, "stdout", _BrokenStdout())
    # main() redirects the real stdout fd to devnull; keep pytest's fd intact.
    monkeypatch.setattr(cli.os, "dup2", lambda *args: None)


def test_skills_output_to_closed_pipe_exits_141(monkeypatch):
    _break_stdout(monkeypatch)
    assert cli.main(["skills"]) == 141


def test_help_to_closed_pipe_exits_141(monkeypatch):
    _break_stdout(monkeypatch)
    assert cli.main(["--help"]) == 141
