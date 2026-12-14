"""Ctrl-C outside `bruhos run` must exit 130, not dump a traceback.

`cmd_run` already maps KeyboardInterrupt to 130, but the other subcommands
(eval can run for a long time against a network brain, verify/lerobot can be
interrupted while reading a large trace) let it propagate out of `main()`,
so the console entry point printed a full traceback. The dispatch in
`main()` is the one place every subcommand passes through.
"""

from bruhos import cli


def _interrupted(args):
    raise KeyboardInterrupt


def test_main_returns_130_when_eval_is_interrupted(monkeypatch):
    monkeypatch.setattr(cli, "cmd_eval", _interrupted)
    assert cli.main(["eval"]) == 130


def test_main_returns_130_when_verify_is_interrupted(monkeypatch):
    monkeypatch.setattr(cli, "cmd_verify", _interrupted)
    assert cli.main(["verify", "traces/episode"]) == 130


def test_main_still_dispatches_normally(monkeypatch):
    monkeypatch.setattr(cli, "cmd_skills", lambda args: 0)
    assert cli.main(["skills"]) == 0
