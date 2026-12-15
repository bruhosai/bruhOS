from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "bruhos" / "dashboard" / "web"


def test_filter_result_has_a_live_region():
    html = (WEB / "index.html").read_text()
    # Present in the initial markup (live regions added later are unreliable)
    # and hidden visually only, so it stays in the accessibility tree.
    assert 'id="filter-status"' in html
    assert 'class="visually-hidden"' in html
    assert 'role="status"' in html
    css = (WEB / "styles.css").read_text()
    assert ".visually-hidden" in css
    assert "display: none" not in css.split(".visually-hidden", 1)[1].split("}", 1)[0]


def test_filter_click_announces_shown_count():
    js = (WEB / "app.js").read_text()
    # renderEpisodes reports how many episodes it showed (0 for the empty
    # "No episodes match this filter." state)...
    assert "return filtered.length;" in js
    assert "return 0;" in js
    # ...and only the filter click handler writes the announcement, so the
    # 2-second poll re-render cannot spam the live region.
    assert js.count('$("filter-status")') == 1
    click_handler = js.split('addEventListener("click"', 1)[1].split("async function update", 1)[0]
    assert '$("filter-status").textContent' in click_handler
    assert "shown." in click_handler
