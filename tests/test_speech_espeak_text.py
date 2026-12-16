"""EspeakTTS.say() takes plain text: espeak-ng phoneme markup must not pass through."""

import bruhos.speech as speech


def _say(monkeypatch, text):
    calls = []
    monkeypatch.setattr(speech.subprocess, "run", lambda argv, **kw: calls.append((argv, kw)))
    tts = speech.EspeakTTS.__new__(speech.EspeakTTS)
    tts.cfg, tts.bin = speech.SpeechConfig(), "espeak-ng"
    tts.say(text)
    return calls[0]


def test_phoneme_markup_is_not_passed_to_espeak(monkeypatch):
    argv, kw = _say(monkeypatch, "Status [[h@'loU]] done")
    assert argv == ["espeak-ng", "-v", "en-us", "--stdin"]
    assert b"[[" not in kw["input"]
    assert kw["input"] == b"Status [ [h@'loU]] done"


def test_nested_brackets_leave_no_phoneme_opener(monkeypatch):
    _, kw = _say(monkeypatch, "[[[h@'loU]]]")
    assert b"[[" not in kw["input"]


def test_plain_text_is_unchanged(monkeypatch):
    _, kw = _say(monkeypatch, "Hello [world], the block is red.")
    assert kw["input"] == b"Hello [world], the block is red."
