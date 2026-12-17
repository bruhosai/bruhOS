from pathlib import Path
import re

CSS = (
    Path(__file__).resolve().parents[1]
    / "bruhos" / "dashboard" / "web" / "styles.css"
).read_text()


def _block(selector):
    match = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", CSS)
    assert match, f"{selector} rule missing"
    return match.group(1)


def test_skip_link_is_clipped_until_focused():
    # The skip link must not paint before focus even if its off-screen
    # transform is overridden; clip-path is the standard visually-hidden
    # guard, and focus must remove the clip so the link is fully visible.
    assert "clip-path: inset(50%)" in _block(".skip")
    assert "clip-path: none" in _block(".skip:focus")
