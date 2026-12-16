from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "bruhos" / "dashboard" / "web"


def _contrast_block():
    css = (WEB / "styles.css").read_text()
    assert "@media (prefers-contrast: more)" in css
    return css.split("@media (prefers-contrast: more)", 1)[1]


def test_contrast_mode_makes_translucent_surfaces_solid():
    block = _contrast_block()
    # The episode panel and status pill are translucent over the sky
    # gradient by default (#ffffffc9 / #ffffff29); a user who asked the
    # OS for more contrast gets solid surfaces with dark borders.
    panel = block.split(".activity-panel", 1)[1].split("}", 1)[0]
    assert "background: #fff" in panel
    assert "border-color: var(--cobalt-d)" in panel
    pill = block.split(".status-pill {", 1)[1].split("}", 1)[0]
    assert "background: #fff" in pill
    assert "color: var(--cobalt-d)" in pill
    # The offline dot is gold (#f2c46d, ~1.6:1 on white) by default.
    assert ".status-pill.offline i" in block


def test_contrast_mode_distinguishes_selected_filter_without_shadow():
    block = _contrast_block()
    # By default the pressed filter is a white pill on a near-white
    # translucent track, told apart mainly by a soft shadow.
    pressed = block.split('.filters button[aria-pressed="true"]', 1)[1].split("}", 1)[0]
    assert "background: var(--cobalt)" in pressed
    assert "color: #fff" in pressed
    assert "box-shadow: none" in pressed
    # Faded helper text goes back to full opacity.
    assert "opacity: 1" in block.split(".trace-note", 1)[1].split("}", 1)[0]
