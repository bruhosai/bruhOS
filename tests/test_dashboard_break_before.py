from pathlib import Path


def test_print_keeps_trace_note_and_footer_with_preceding_content():
    css = (
        Path(__file__).parents[1] / "bruhos" / "dashboard" / "web" / "styles.css"
    ).read_text()
    print_block = css.split("@media print", 1)[1]
    assert ".trace-note" in print_block
    assert "footer" in print_block
    assert "break-before: avoid" in print_block
