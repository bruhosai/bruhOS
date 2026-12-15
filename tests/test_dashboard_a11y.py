from html.parser import HTMLParser
from pathlib import Path


class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self._current = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._current = (dict(attrs), [])

    def handle_data(self, data):
        if self._current is not None:
            self._current[1].append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._current is not None:
            attrs, text = self._current
            self.links.append((attrs, "".join(text).strip()))
            self._current = None


def test_new_tab_links_warn_in_accessible_name():
    html = (Path(__file__).parents[1] / "bruhos/dashboard/web/index.html").read_text()
    parser = _Links()
    parser.feed(html)
    new_tab = [(a, t) for a, t in parser.links if a.get("target") == "_blank"]
    assert new_tab, "expected the dashboard's external links"
    for attrs, visible in new_tab:
        label = attrs.get("aria-label", "")
        # Screen-reader/keyboard users get no warning otherwise: two of the
        # links have no visual new-tab cue at all, and Back cannot return
        # from a tab they did not know opened.
        assert label.endswith("(opens in new tab)"), (attrs.get("href"), label)
        # Label-in-name: the accessible name starts with the visible text
        # so voice-control users can still target the link by what they see.
        assert label.startswith(visible.replace("↗", "").strip()), (visible, label)
