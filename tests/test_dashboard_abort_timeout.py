"""Regression: the trace console must not require AbortSignal.timeout."""

from pathlib import Path


def test_status_fetch_guards_abort_signal_timeout():
    app_js = (
        Path(__file__).resolve().parents[1]
        / "bruhos"
        / "dashboard"
        / "web"
        / "app.js"
    ).read_text()
    # Browsers without AbortSignal.timeout (older Safari/Firefox) threw on
    # every poll before fetch ran, leaving the console permanently
    # "disconnected" against a healthy local server.
    assert "AbortSignal.timeout" in app_js
    assert 'typeof AbortSignal !== "undefined" && AbortSignal.timeout' in app_js
    assert "signal: AbortSignal.timeout(5000)" not in app_js
