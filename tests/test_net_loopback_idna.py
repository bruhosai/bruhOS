"""IDNA-normalised loopback spellings are loopback.

The resolver and http.client apply IDNA nameprep before connecting, so a
fullwidth "ｌｏｃａｌｈｏｓｔ" or ideographic-dot "127。0。0。1" host really
reaches this machine. is_loopback/require_secure must judge that same
normalised name instead of refusing it as a foreign cleartext host.
"""
from bruhos._net import is_loopback, require_secure
from bruhos.brain.adapters.openai import OpenAICompatPlanner


def test_idna_loopback_spellings_are_loopback():
    for host in ("ｌｏｃａｌｈｏｓｔ", "ＬＯＣＡＬＨＯＳＴ", "127。0。0。1",
                 "１２７.０.０.１", "127．0．0．1"):
        assert is_loopback(host), host


def test_idna_foreign_spellings_stay_foreign():
    for host in ("ｅｖｉｌ.example", "localhost。evil.example",
                 "127。0。0。1。evil.example", "evil.example", "", None):
        assert not is_loopback(host), host


def test_plain_loopback_unchanged():
    for host in ("localhost", "LOCALHOST", "127.0.0.1", "::1", "[::1]"):
        assert is_loopback(host), host


def test_api_key_allowed_to_idna_loopback_over_http():
    OpenAICompatPlanner(base_url="http://ｌｏｃａｌｈｏｓｔ:8080/v1", api_key="sk-test")
    require_secure("ws://127。0。0。1:9100", "the token")


def test_api_key_still_refused_to_idna_foreign_over_http():
    try:
        OpenAICompatPlanner(base_url="http://ｅｖｉｌ.example/v1", api_key="sk-test")
    except ValueError as e:
        assert "cleartext" in str(e)
    else:
        raise AssertionError("foreign cleartext host was not refused")
